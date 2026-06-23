#!/usr/bin/env python3
"""Ejecutor uniforme del CLI `notebooklm` desde el entorno aislado de la skill.

Por que existe: el motor (paquete `notebooklm-py`) se instala en un venv dedicado
(`~/.notebooklm-venv`) para no chocar con el Python del sistema. El ejecutable vive
en `Scripts/notebooklm.exe` (Windows) o `bin/notebooklm` (Linux/Mac). Este wrapper
encuentra el binario correcto en cualquier sistema operativo y le pasa los argumentos,
devolviendo su mismo codigo de salida. Asi la SKILL puede usar SIEMPRE el mismo
comando: `python nlm.py <lo-que-sea>`.

Uso:
    python nlm.py list
    python nlm.py auth check --test
    python nlm.py ask "Resume el notebook"
"""
import os
import subprocess
import sys
from pathlib import Path

# La consola de Windows usa cp1252 y no puede imprimir acentos; forzamos UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

VENV = Path(os.environ.get("NOTEBOOKLM_VENV", Path.home() / ".notebooklm-venv"))


def notebooklm_exe() -> Path:
    """Ruta del ejecutable notebooklm dentro del venv, segun el SO."""
    if os.name == "nt":
        return VENV / "Scripts" / "notebooklm.exe"
    return VENV / "bin" / "notebooklm"


def main() -> int:
    exe = notebooklm_exe()
    if not exe.exists():
        sys.stderr.write(
            f"[nlm] No encuentro el motor en {exe}.\n"
            f"[nlm] Instalalo primero con:  python setup.py\n"
        )
        return 127
    # Heredamos stdin/stdout/stderr para que la salida (tablas, JSON) pase tal cual.
    return subprocess.call([str(exe), *sys.argv[1:]])


if __name__ == "__main__":
    raise SystemExit(main())
