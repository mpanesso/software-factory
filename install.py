#!/usr/bin/env python3
"""Envoltorio en la raíz para instalar el skill software-factory.

Uso:
  python install.py --target . --sprint 1 --git-provider github ...

El instalador real vive en .claude/skills/software-factory/scripts/install.py.
Este archivo solo lo invoca con rutas relativas a esta raíz.
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INSTALLER = ROOT / ".claude" / "skills" / "software-factory" / "scripts" / "install.py"

if not INSTALLER.exists():
    sys.exit("No se encontró el instalador en .claude/skills/software-factory/scripts/install.py")

raise SystemExit(
    subprocess.run([sys.executable, str(INSTALLER), *sys.argv[1:]]).returncode
)
