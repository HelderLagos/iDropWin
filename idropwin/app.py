"""iDropWin: ícone na bandeja + janela própria + servidor de arquivos."""

import ctypes
import os
import subprocess
import sys
import threading
import webbrowser
import winreg
from pathlib import Path

from . import server
from .tray import Tray, user32, kernel32

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
WINDOW_TITLE = "iDropWin"
ERROR_ALREADY_EXISTS = 183
SW_RESTORE = 9

user32.FindWindowW.restype = ctypes.c_void_p
user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
user32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
user32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
user32.MessageBoxW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_uint]
kernel32.CreateMutexW.restype = ctypes.c_void_p
kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]


# ---------------------------------------------------------------- janela

def _edge():
    for base in (os.environ.get("ProgramFiles(x86)"), os.environ.get("ProgramFiles"), os.environ.get("LOCALAPPDATA")):
        if base:
            exe = Path(base) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
            if exe.exists():
                return exe
    return None


def open_window():
    """Abre o painel numa janela própria (Edge em modo app, sem barra de endereço).
    Se já estiver aberta, só traz para a frente."""
    hwnd = user32.FindWindowW(None, WINDOW_TITLE)
    if hwnd:
        user32.ShowWindow(hwnd, SW_RESTORE)
        user32.SetForegroundWindow(hwnd)
        return
    url = server.dashboard_url()
    edge = _edge()
    if not edge:
        webbrowser.open(url)
        return
    subprocess.Popen([
        str(edge), f"--app={url}", f"--user-data-dir={server.DATA / 'janela'}",
        "--window-size=1080,820", "--no-first-run", "--no-default-browser-check",
        "--disable-features=Translate,msEdgeSidebarV2", "--disable-sync",
    ])


def open_folder():
    os.startfile(server.RECV)


# ---------------------------------------------------------------- iniciar com o Windows

def _launch_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --segundo-plano'
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    entry = Path(__file__).resolve().parent.parent / "iDropWin.pyw"
    return f'"{pythonw}" "{entry}" --segundo-plano'


def starts_with_windows():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, "iDropWin")
            return True
    except OSError:
        return False


def toggle_startup():
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
        if starts_with_windows():
            winreg.DeleteValue(k, "iDropWin")
        else:
            winreg.SetValueEx(k, "iDropWin", 0, winreg.REG_SZ, _launch_command())


# ---------------------------------------------------------------- principal

def main():
    background = "--segundo-plano" in sys.argv

    # uma instância só: se já estiver rodando, abrir de novo só mostra a janela
    kernel32.CreateMutexW(None, False, "Local\\iDropWin")
    if ctypes.get_last_error() == ERROR_ALREADY_EXISTS:
        open_window()
        return

    try:
        httpd = server.start()
    except OSError:
        user32.MessageBoxW(None, f"A porta {server.PORT} já está sendo usada por outro programa.\n"
                                 f"Troque a porta em {server.CONFIG_PATH}.", "iDropWin", 0x10)
        return
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    ip = server.local_ips()[0]
    tray = Tray(
        icon_path=server.ICON,
        tooltip=f"iDropWin\nPronto em {ip}",
        on_double_click=open_window,
        on_balloon_click=open_folder,
        menu=[
            ("Abrir iDropWin", open_window),
            ("Abrir pasta de recebidos", open_folder),
            None,
            (lambda: ("Iniciar com o Windows", starts_with_windows()), toggle_startup),
            None,
            ("Sair", lambda: tray.quit()),
        ],
    )

    def received(names):
        if len(names) == 1:
            tray.notify("Recebido do iPhone", names[0])
        else:
            tray.notify(f"{len(names)} arquivos recebidos do iPhone",
                        ", ".join(names[:3]) + ("…" if len(names) > 3 else ""))

    server.on_received = received
    server.on_quit = tray.quit

    if not background:
        open_window()
    tray.run()
    httpd.shutdown()
