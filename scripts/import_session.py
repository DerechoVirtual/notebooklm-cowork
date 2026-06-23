#!/usr/bin/env python3
"""Importa una sesion de NotebookLM ya generada. Pensado para entornos SIN navegador
(Cowork Cloud, servidores headless), donde no se puede hacer el login por ventana.

Como conseguir la sesion (una sola vez, en tu PC local con navegador):
    1. Instala el motor:           python setup.py --browser
    2. Inicia sesion por ventana:  python login.py
    3. Se crea el archivo:         ~/.notebooklm/profiles/default/storage_state.json
    4. Copia el CONTENIDO de ese archivo (es un JSON con tus cookies de Google).

Luego, en el entorno cloud, importalo con este script:
    python import_session.py --file /ruta/al/storage_state.json
    python import_session.py --stdin           # y pega el JSON por entrada estandar

Alternativa sin archivo: exporta la variable de entorno NOTEBOOKLM_AUTH_JSON con ese
mismo JSON y el motor la usara directamente (no necesita disco). Util para secretos.

OJO: este JSON da acceso a tu cuenta de Google. Tratalo como una contrasena.
"""
import json
import os
import sys
from pathlib import Path

# La consola de Windows usa cp1252 y no puede imprimir acentos/emojis; forzamos UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

BOM = "﻿"  # marca de orden de bytes que Windows suele anteponer a los .json


def profile_storage_path() -> Path:
    home = Path(os.environ.get("NOTEBOOKLM_HOME", Path.home() / ".notebooklm"))
    return home / "profiles" / "default" / "storage_state.json"


def read_input() -> str:
    if "--file" in sys.argv:
        idx = sys.argv.index("--file")
        if idx + 1 >= len(sys.argv):
            sys.exit("Falta la ruta despues de --file.")
        # utf-8-sig descarta el BOM automaticamente al leer de archivo.
        return Path(sys.argv[idx + 1]).expanduser().read_text(encoding="utf-8-sig")
    if "--stdin" in sys.argv or not sys.stdin.isatty():
        return sys.stdin.read()
    sys.exit("Indica el origen del JSON: --file <ruta>  o  --stdin (y pega el contenido).")


def validate(raw: str) -> dict:
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError as exc:
        sys.exit(f"ERROR: el contenido no es JSON valido: {exc}")
    cookies = obj.get("cookies") if isinstance(obj, dict) else None
    if not cookies:
        sys.exit("ERROR: el JSON no tiene 'cookies'. No parece un storage_state.json de NotebookLM.")
    names = {c.get("name") for c in cookies}
    if "SID" not in names:
        sys.exit("ERROR: falta la cookie 'SID' de Google: la sesion no es valida o esta incompleta.")
    if not any("google" in (c.get("domain") or "") for c in cookies):
        sys.exit("ERROR: no hay cookies de google.com: no es una sesion de NotebookLM.")
    return obj


def main() -> None:
    raw = read_input().lstrip(BOM).strip()  # tolera BOM tambien por --stdin
    if not raw:
        sys.exit("No recibi ningun contenido.")
    obj = validate(raw)
    dest = profile_storage_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(obj), encoding="utf-8")
    try:
        os.chmod(dest, 0o600)  # restringir permisos (no-op real en Windows)
    except OSError:
        pass
    print(f"OK: sesion importada ({len(obj['cookies'])} cookies) en:\n   {dest}")
    print("\nVerifica que funciona con:")
    print("   python nlm.py auth check --test")


if __name__ == "__main__":
    main()
