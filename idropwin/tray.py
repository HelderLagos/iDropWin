"""Ícone na bandeja do Windows (perto do relógio), feito direto com a API Win32 via ctypes."""

import ctypes
import ctypes.wintypes as wt
import queue

user32 = ctypes.WinDLL("user32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

LRESULT = ctypes.c_ssize_t
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)

WM_DESTROY, WM_CLOSE, WM_COMMAND, WM_NULL = 0x0002, 0x0010, 0x0111, 0x0000
WM_LBUTTONUP, WM_LBUTTONDBLCLK, WM_RBUTTONUP = 0x0202, 0x0203, 0x0205
WM_APP = 0x8000
WM_TRAY = WM_APP + 1      # eventos do ícone
WM_WAKE = WM_APP + 2      # outra thread pediu algo (aviso, sair)
NIN_BALLOONUSERCLICK = 0x0405
NIM_ADD, NIM_MODIFY, NIM_DELETE = 0, 1, 2
NIF_MESSAGE, NIF_ICON, NIF_TIP, NIF_INFO = 0x1, 0x2, 0x4, 0x10
NIIF_USER, NIIF_LARGE_ICON = 0x4, 0x20
MF_STRING, MF_CHECKED, MF_SEPARATOR = 0x0, 0x8, 0x800
TPM_RIGHTBUTTON, TPM_RETURNCMD = 0x2, 0x100
IMAGE_ICON, LR_LOADFROMFILE = 1, 0x10
SM_CXSMICON, SM_CXICON = 49, 11
IDI_APPLICATION = 32512


class WNDCLASSW(ctypes.Structure):
    _fields_ = [("style", wt.UINT), ("lpfnWndProc", WNDPROC), ("cbClsExtra", ctypes.c_int),
                ("cbWndExtra", ctypes.c_int), ("hInstance", wt.HINSTANCE), ("hIcon", wt.HICON),
                ("hCursor", wt.HANDLE), ("hbrBackground", wt.HBRUSH),
                ("lpszMenuName", wt.LPCWSTR), ("lpszClassName", wt.LPCWSTR)]


class GUID(ctypes.Structure):
    _fields_ = [("Data1", wt.DWORD), ("Data2", wt.WORD), ("Data3", wt.WORD), ("Data4", ctypes.c_ubyte * 8)]


class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("hWnd", wt.HWND), ("uID", wt.UINT), ("uFlags", wt.UINT),
                ("uCallbackMessage", wt.UINT), ("hIcon", wt.HICON), ("szTip", wt.WCHAR * 128),
                ("dwState", wt.DWORD), ("dwStateMask", wt.DWORD), ("szInfo", wt.WCHAR * 256),
                ("uVersion", wt.UINT), ("szInfoTitle", wt.WCHAR * 64), ("dwInfoFlags", wt.DWORD),
                ("guidItem", GUID), ("hBalloonIcon", wt.HICON)]


def _sig(fn, res, *args):
    fn.restype, fn.argtypes = res, list(args)


_sig(user32.DefWindowProcW, LRESULT, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
_sig(user32.RegisterClassW, wt.ATOM, ctypes.POINTER(WNDCLASSW))
_sig(user32.CreateWindowExW, wt.HWND, wt.DWORD, wt.LPCWSTR, wt.LPCWSTR, wt.DWORD, ctypes.c_int,
     ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND, wt.HMENU, wt.HINSTANCE, wt.LPVOID)
_sig(user32.DestroyWindow, wt.BOOL, wt.HWND)
_sig(user32.PostMessageW, wt.BOOL, wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM)
_sig(user32.GetMessageW, wt.BOOL, ctypes.POINTER(wt.MSG), wt.HWND, wt.UINT, wt.UINT)
_sig(user32.TranslateMessage, wt.BOOL, ctypes.POINTER(wt.MSG))
_sig(user32.DispatchMessageW, LRESULT, ctypes.POINTER(wt.MSG))
_sig(user32.PostQuitMessage, None, ctypes.c_int)
_sig(user32.RegisterWindowMessageW, wt.UINT, wt.LPCWSTR)
_sig(user32.LoadImageW, wt.HANDLE, wt.HINSTANCE, wt.LPCWSTR, wt.UINT, ctypes.c_int, ctypes.c_int, wt.UINT)
_sig(user32.LoadIconW, wt.HICON, wt.HINSTANCE, wt.LPVOID)
_sig(user32.GetSystemMetrics, ctypes.c_int, ctypes.c_int)
_sig(user32.CreatePopupMenu, wt.HMENU)
_sig(user32.AppendMenuW, wt.BOOL, wt.HMENU, wt.UINT, ctypes.c_size_t, wt.LPCWSTR)
_sig(user32.SetMenuDefaultItem, wt.BOOL, wt.HMENU, wt.UINT, wt.UINT)
_sig(user32.TrackPopupMenu, ctypes.c_int, wt.HMENU, wt.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, wt.HWND, wt.LPVOID)
_sig(user32.DestroyMenu, wt.BOOL, wt.HMENU)
_sig(user32.GetCursorPos, wt.BOOL, ctypes.POINTER(wt.POINT))
_sig(user32.SetForegroundWindow, wt.BOOL, wt.HWND)
_sig(shell32.Shell_NotifyIconW, wt.BOOL, wt.DWORD, ctypes.POINTER(NOTIFYICONDATAW))
_sig(kernel32.GetModuleHandleW, wt.HMODULE, wt.LPCWSTR)


class Tray:
    """menu: lista de (texto, função) ou None para separador.
    Um item com texto que é função devolve (texto, marcado) na hora de abrir o menu."""

    def __init__(self, icon_path, tooltip, on_double_click, menu, on_balloon_click=None):
        self.on_double_click = on_double_click
        self.on_balloon_click = on_balloon_click
        self.menu = menu
        self.tooltip = tooltip
        self._queue = queue.Queue()
        self._proc = WNDPROC(self._wndproc)  # guarda a referência para o GC não apagar
        self._taskbar_created = user32.RegisterWindowMessageW("TaskbarCreated")

        hinst = kernel32.GetModuleHandleW(None)
        cls = WNDCLASSW(lpfnWndProc=self._proc, hInstance=hinst, lpszClassName="iDropWinTray")
        user32.RegisterClassW(ctypes.byref(cls))
        # janela escondida que só recebe as mensagens do ícone
        self.hwnd = user32.CreateWindowExW(0, "iDropWinTray", "iDropWin (bandeja)", 0,
                                           0, 0, 0, 0, None, None, hinst, None)

        def load(size):
            h = user32.LoadImageW(None, str(icon_path), IMAGE_ICON, size, size, LR_LOADFROMFILE)
            return h or user32.LoadIconW(None, ctypes.c_void_p(IDI_APPLICATION))

        self.icon_small = load(user32.GetSystemMetrics(SM_CXSMICON))
        self.icon_big = load(user32.GetSystemMetrics(SM_CXICON))
        self._add()

    # ---- ícone

    def _data(self, flags):
        nid = NOTIFYICONDATAW()
        nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        nid.hWnd, nid.uID, nid.uFlags = self.hwnd, 1, flags
        nid.uCallbackMessage = WM_TRAY
        nid.hIcon = self.icon_small
        nid.szTip = self.tooltip[:127]
        return nid

    def _add(self):
        if not shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self._data(NIF_MESSAGE | NIF_ICON | NIF_TIP))):
            print("Não consegui pôr o ícone na bandeja. Erro", ctypes.get_last_error())

    def _balloon(self, title, text):
        nid = self._data(NIF_INFO)
        nid.szInfoTitle, nid.szInfo = title[:63], text[:255]
        nid.dwInfoFlags = NIIF_USER | NIIF_LARGE_ICON
        nid.hBalloonIcon = self.icon_big
        shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(nid))

    # ---- chamadas seguras de qualquer thread

    def notify(self, title, text):
        self._queue.put(("aviso", title, text))
        user32.PostMessageW(self.hwnd, WM_WAKE, 0, 0)

    def set_tooltip(self, text):
        self._queue.put(("dica", text))
        user32.PostMessageW(self.hwnd, WM_WAKE, 0, 0)

    def quit(self):
        user32.PostMessageW(self.hwnd, WM_CLOSE, 0, 0)

    # ---- menu e mensagens

    def _show_menu(self):
        hmenu = user32.CreatePopupMenu()
        actions = {}
        for i, item in enumerate(self.menu, start=1):
            if item is None:
                user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, None)
                continue
            label, fn = item
            checked = False
            if callable(label):
                label, checked = label()
            user32.AppendMenuW(hmenu, MF_STRING | (MF_CHECKED if checked else 0), i, label)
            actions[i] = fn
        user32.SetMenuDefaultItem(hmenu, 1, False)
        pt = wt.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.SetForegroundWindow(self.hwnd)  # sem isso o menu não fecha ao clicar fora
        cmd = user32.TrackPopupMenu(hmenu, TPM_RIGHTBUTTON | TPM_RETURNCMD, pt.x, pt.y, 0, self.hwnd, None)
        user32.PostMessageW(self.hwnd, WM_NULL, 0, 0)
        user32.DestroyMenu(hmenu)
        if cmd in actions:
            self._safe(actions[cmd])

    @staticmethod
    def _safe(fn, *args):
        try:
            fn(*args)
        except Exception as e:  # um erro num clique não pode derrubar o app
            print("Erro no menu:", e)

    def _wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_TRAY:
            event = lparam & 0xFFFF
            if event == WM_LBUTTONDBLCLK:
                self._safe(self.on_double_click)
            elif event == WM_RBUTTONUP:
                self._show_menu()
            elif event == NIN_BALLOONUSERCLICK and self.on_balloon_click:
                self._safe(self.on_balloon_click)
            return 0
        if msg == WM_WAKE:
            while not self._queue.empty():
                job = self._queue.get_nowait()
                if job[0] == "aviso":
                    self._balloon(job[1], job[2])
                elif job[0] == "dica":
                    self.tooltip = job[1]
                    shell32.Shell_NotifyIconW(NIM_MODIFY, ctypes.byref(self._data(NIF_TIP)))
            return 0
        if msg == self._taskbar_created:  # o Explorer reiniciou: põe o ícone de volta
            self._add()
            return 0
        if msg == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if msg == WM_DESTROY:
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self._data(0)))
            user32.PostQuitMessage(0)
            return 0
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def run(self):
        """Laço de mensagens. Bloqueia até o ícone ser fechado."""
        msg = wt.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
