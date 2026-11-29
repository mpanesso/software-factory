"""Standalone, standard-library controls for Software Factory (Python 3.10+)."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

GATES = tuple(f"G{i}" for i in range(5))

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()

def clean_commit(root):
    if git(root, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Gate execution requires a clean checkout")
    return git(root, "rev-parse", "HEAD")

def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def validate_policy(policy):
    if not isinstance(policy, dict) or set(policy) != set(GATES):
        raise ValueError("Policy must define exactly G0-G4")
    for gate, checks in policy.items():
        if not isinstance(checks, list) or not checks:
            raise ValueError(f"{gate}: nonempty checks required")
        seen = set()
        for check in checks:
            if not isinstance(check, dict) or set(check) != {"id", "argv", "timeout"}:
                raise ValueError(f"{gate}: invalid check fields")
            name, argv, timeout = check["id"], check["argv"], check["timeout"]
            if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name in seen:
                raise ValueError(f"{gate}: invalid or duplicate check id")
            seen.add(name)
            if not isinstance(argv, list) or not argv or any(not isinstance(x, str) or not x for x in argv):
                raise ValueError(f"{gate}: argv must contain nonempty strings")
            if type(timeout) is not int or not 1 <= timeout <= 3600:
                raise ValueError(f"{gate}: timeout out of range")

def run_gates(root, policy_path, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    if output == root or root in output.parents:
        raise ValueError("Evidence must be stored outside the checkout")
    policy_path = Path(policy_path).resolve()
    if policy_path == root or root in policy_path.parents:
        raise ValueError("Use a trusted policy outside the candidate checkout")
    raw = policy_path.read_bytes()
    policy = json.loads(raw)
    validate_policy(policy)
    commit = clean_commit(root)
    # Never reuse stale reports; reserve a fresh directory for each run.
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema_version": 1, "commit": commit,
              "policy_sha256": hashlib.sha256(raw).hexdigest(), "gates": {},
              "status": "RUNNING"}
    atomic_json(output / "report.json", report)
    for gate in GATES:
        results = []
        for check in policy[gate]:
            log = output / f"{gate}-{check['id']}.log"
            started = dt.datetime.now(dt.timezone.utc).isoformat()
            code, error = None, None
            with log.open("wb") as stream:
                try:
                    result = subprocess.run(check["argv"], cwd=root, stdout=stream,
                                            stderr=subprocess.STDOUT, timeout=check["timeout"],
                                            shell=False, check=False)
                    code = result.returncode
                except (OSError, subprocess.TimeoutExpired) as exc:
                    error = type(exc).__name__
            unchanged = False
            try:
                unchanged = clean_commit(root) == commit
            except (ValueError, subprocess.CalledProcessError):
                pass
            passed = code == 0 and error is None and unchanged
            results.append({"id": check["id"], "argv": check["argv"], "started": started,
                            "exit_code": code, "error": error, "checkout_unchanged": unchanged,
                            "status": "PASSED" if passed else "FAILED",
                            "log": log.name, "log_sha256": hashlib.sha256(log.read_bytes()).hexdigest()})
            if not passed:
                break
        passed = len(results) == len(policy[gate]) and all(r["status"] == "PASSED" for r in results)
        report["gates"][gate] = {"status": "PASSED" if passed else "FAILED", "checks": results}
        if not passed:
            report["status"] = "FAILED"
            atomic_json(output / "report.json", report)
            return False
        atomic_json(output / "report.json", report)
    report["status"] = "PASSED"
    atomic_json(output / "report.json", report)
    return True

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--policy", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        return 0 if run_gates(args.root, args.policy, args.output) else 1
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f"Blocked: {exc}\n")

if __name__ == "__main__":
    raise SystemExit(main())
