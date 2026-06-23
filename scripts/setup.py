#!/usr/bin/env python3
"""Instala (o repara) el motor de NotebookLM en un entorno aislado. Idempotente.

El motor es el paquete PyPI `notebooklm-py`, que da acceso programatico a Google
NotebookLM (que NO tiene API oficial: se automatiza la sesion web). Lo instalamos
en un venv dedicado en `~/.notebooklm-venv` para no tocar el Python del sistema.

Dos perfiles de instalacion:
  - BASE (por defecto): suficiente para OPERAR cuando ya hay sesion (cookies). Ligero.
    Ideal para Cowork Cloud / servidores headless, donde el login se hace por cookies.
  - NAVEGADOR (--browser): ademas instala Playwright + Chromium para poder hacer el
    login por VENTANA en equipos con pantalla (Windows/Mac/Linux de escritorio).

Uso:
    python setup.py                 # instala el motor base
    python setup.py --browser       # + soporte de navegador para login por ventana
    python setup.py --force         # reinstala/actualiza aunque ya exista
"""
import os
import subprocess
import sys
import venv
from pathlib import Path

# La consola de Windows usa cp1252 y no puede imprimir acentos/emojis; forzamos UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

VENV = Path(os.environ.get("NOTEBOOKLM_VENV", Path.home() / ".notebooklm-venv"))


def venv_python(v: Path) -> Path:
    return v / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def venv_nlm(v: Path) -> Path:
    return v / ("Scripts/notebooklm.exe" if os.name == "nt" else "bin/notebooklm")


def run(cmd) -> None:
    print("→", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True)


def ensure_min_python() -> None:
    if sys.version_info < (3, 10):
        sys.exit(
            f"Se requiere Python 3.10+ para crear el entorno; este es "
            f"{sys.version.split()[0]}. Instala Python 3.10 o superior y reintenta."
        )


def main() -> None:
    want_browser = "--browser" in sys.argv
    force = "--force" in sys.argv
    nlm = venv_nlm(VENV)

    if nlm.exists() and not force:
        print(f"✓ Motor ya instalado en {VENV}")
    else:
        ensure_min_python()
        if not venv_python(VENV).exists():
            print(f"Creando entorno aislado en {VENV} ...", flush=True)
            venv.EnvBuilder(with_pip=True, clear=False).create(str(VENV))
        py = venv_python(VENV)
        run([str(py), "-m", "pip", "install", "--upgrade", "pip", "--quiet"])
        pkg = "notebooklm-py[browser]" if want_browser else "notebooklm-py"
        run([str(py), "-m", "pip", "install", "--upgrade", pkg])
        if want_browser:
            # Chromium para el login por ventana. En Linux puede requerir libs del
            # sistema (playwright install-deps); si falla, en Windows se usa Edge.
            try:
                run([str(py), "-m", "playwright", "install", "chromium"])
            except subprocess.CalledProcessError:
                print(
                    "⚠ No pude instalar el Chromium de Playwright. En Windows el login "
                    "usa Microsoft Edge igualmente (--browser msedge), asi que puedes "
                    "continuar.",
                    flush=True,
                )

    # Verificacion final
    run([str(nlm), "--version"])
    print(f"\n✅ Motor listo. Ejecutable: {nlm}")
    print("Siguiente paso: iniciar sesion (login.py con pantalla, o import_session.py en cloud).")


if __name__ == "__main__":
    main()
