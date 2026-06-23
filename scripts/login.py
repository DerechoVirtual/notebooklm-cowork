#!/usr/bin/env python3
"""Login interactivo de NotebookLM por VENTANA de navegador (equipos CON pantalla).

- Windows: usa Microsoft Edge. El Chromium incluido de Playwright falla en muchos
  Windows con 'spawn UNKNOWN', por eso forzamos Edge. Ademas intenta traer la
  ventana al frente (best-effort) porque a veces queda detras de otras ventanas.
- macOS / Linux de escritorio: usa el Chromium de Playwright (o --browser chrome).
- Headless (Cowork Cloud / servidores SIN pantalla): aqui NO funciona; usa en su
  lugar import_session.py (login por cookies).

El login abre el navegador, el usuario inicia sesion en su cuenta de Google y entra
en notebooklm.google.com; la sesion se guarda sola (timeout ~5 min).

Uso:
    python login.py                    # navegador segun el SO
    python login.py --browser chrome   # forzar Google Chrome del sistema
    python login.py --fresh            # perfil limpio (para cambiar de cuenta)
"""
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

# La consola de Windows usa cp1252 y no puede imprimir acentos/emojis; forzamos UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

VENV = Path(os.environ.get("NOTEBOOKLM_VENV", Path.home() / ".notebooklm-venv"))


def venv_nlm() -> Path:
    return VENV / ("Scripts/notebooklm.exe" if os.name == "nt" else "bin/notebooklm")


def is_headless() -> bool:
    """True si no hay entorno grafico (Linux sin DISPLAY/WAYLAND)."""
    if os.name == "nt" or sys.platform == "darwin":
        return False
    return not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))


def chosen_browser() -> str:
    if "--browser" in sys.argv:
        return sys.argv[sys.argv.index("--browser") + 1]
    return "msedge" if os.name == "nt" else "chromium"


def bring_window_to_front_windows() -> None:
    """Best-effort: trae al frente la ventana del navegador de login (solo Windows).

    Util cuando el usuario tiene muchas ventanas y la del login queda detras. Nunca
    debe romper el login: cualquier fallo se ignora en silencio.
    """
    try:
        import ctypes
        from ctypes import wintypes
    except Exception:
        return
    user32 = ctypes.windll.user32
    enum_proc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    keys = ("Edge", "NotebookLM", "Iniciar sesión", "Sign in", "Google")

    deadline = time.time() + 40
    chosen = None
    while time.time() < deadline and chosen is None:
        matches = []

        def _cb(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length == 0:
                return True
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            if any(k in buf.value for k in keys):
                matches.append((hwnd, buf.value))
            return True

        user32.EnumWindows(enum_proc(_cb), 0)
        for hwnd, title in matches:
            if "Edge" in title:
                chosen = hwnd
                break
        if chosen is None and matches:
            chosen = matches[0][0]
        if chosen is None:
            time.sleep(1.5)

    if chosen:
        user32.ShowWindow(chosen, 9)   # SW_RESTORE
        user32.ShowWindow(chosen, 3)   # SW_MAXIMIZE
        user32.SetForegroundWindow(chosen)


def main() -> int:
    nlm = venv_nlm()
    if not nlm.exists():
        sys.stderr.write("[login] Falta el motor. Ejecuta primero: python setup.py --browser\n")
        return 127
    if is_headless():
        sys.stderr.write(
            "[login] Este entorno no tiene pantalla (headless): no se puede abrir un "
            "navegador aqui.\n"
            "        Usa el login por cookies:\n"
            "          python import_session.py --file <ruta-a-storage_state.json>\n"
            "        Genera ese archivo en tu PC local (con pantalla) ejecutando alli "
            "'notebooklm login'.\n"
        )
        return 2

    browser = chosen_browser()
    cmd = [str(nlm), "login", "--browser", browser]
    if "--fresh" in sys.argv:
        cmd.append("--fresh")

    print(f"Abriendo {browser} para el login de Google...")
    print("→ Inicia sesion en tu cuenta de Google y entra en notebooklm.google.com.")
    print("→ La sesion se guarda sola al detectar el login (tienes ~5 minutos).")
    if os.name == "nt":
        print("→ Si no ves la ventana, mirala en la barra de tareas (icono de Edge).")
        threading.Thread(target=bring_window_to_front_windows, daemon=True).start()

    return subprocess.call(cmd)


if __name__ == "__main__":
    raise SystemExit(main())
