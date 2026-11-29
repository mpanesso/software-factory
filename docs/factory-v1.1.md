# Controles deterministas — primera entrega v1.1

El árbol original de main contiene cinco archivos; no incluye los agentes, SKILL.md, plantillas ni scripts mencionados en README. No se reconstruyen esos archivos a ciegas. Esta entrega añade un runner independiente, sin alterar los flujos originales.

## Uso

Python 3.10+, Git, checkout candidato limpio. El responsable humano/CI define una política JSON **fuera del checkout candidato** con exactamente G0, G1, G2, G3 y G4. Cada gate contiene una lista no vacía de objetos con id único, argv (lista de argumentos sin shell), timeout (segundos, 1–3600). Los comandos deben ser revisados y adaptados al stack; no se aceptan comandos inventados por el agente. No usar comandos triviales como evidencia real.

```sh
python sf_runtime.py --root /ruta/checkout --policy /ruta/confiable/policy.json --output /ruta/evidencia/run-001
python -m unittest discover -s tests -v
```

G0: validadores de contratos; G1: pruebas unitarias/migraciones; G2: escáneres y políticas de severidad; G3: regresión y umbral de cobertura; G4: DoD y trazabilidad. La política debe seleccionar herramientas reales que devuelvan códigos no cero al fallar. La evidencia TDD roja histórica y aprobaciones requieren controles adicionales. G5/G6 permanecen humanos, sin automatizar merge ni despliegue.

El runner ejecuta secuencialmente, detiene al primer fallo, registra SHA de commit y política, código de salida, hashes y logs, y bloquea si detecta cambios en el checkout. Cada ejecución usa un directorio nuevo fuera del checkout. No considera aprobado un reporte RUNNING ni incompleto. Ejecutar de nuevo sobre el SHA final tras cada cambio.

## Límites de seguridad

No es un sandbox ni una prueba criptográfica de que los tests son correctos. Un comando autorizado puede ejecutar código arbitrario del proyecto; ejecutar únicamente en CI aislado, sin secretos de producción, con permisos mínimos y política protegida. Revisar cambios de pruebas y validadores independientemente. Los logs pueden contener información sensible: protegerlos, no publicarlos sin revisión. El runner hereda el entorno; el CI debe sanearlo. Los hashes no sustituyen una firma ni almacenamiento inmutable. La verificación de checkout no detecta cambios transitorios restaurados ni cambios ignorados. El timeout no garantiza terminar todos los procesos descendientes. No se añade un workflow activo porque los permisos y configuración de CI aún requieren revisión.

## Integración gradual

Una vez publicados los archivos originales del skill, conectar el runner al orquestador como condición adicional de G0–G4, preservar check_gates.py como control estructural, implementar estado persistente y permisos efectivos por agente. Hasta entonces el runner es una utilidad independiente, no una sustitución del skill. Para revertir esta entrega, revertir el PR.
