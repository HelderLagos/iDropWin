"""Servidor HTTP do iDropWin: recebe arquivos do iPhone pelo Wi-Fi e entrega arquivos do PC.

Só usa a biblioteca padrão do Python. Quem liga o servidor é o app.py (ícone na bandeja).
"""

import hmac
import http.server
import json
import mimetypes
import os
import re
import secrets
import socket
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse
from pathlib import Path

APP = "iDropWin"
# no .exe do PyInstaller os arquivos ficam em sys._MEIPASS
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
WEB = ROOT / "idropwin" / "web"
ICON = ROOT / "assets" / "idropwin.ico"
DATA = Path(os.environ.get("APPDATA") or Path.home()) / APP
DATA.mkdir(parents=True, exist_ok=True)
CONFIG_PATH = DATA / "config.json"
SHARED = DATA / "para-o-iphone"
CHUNK = 1024 * 1024

# pythonw e o .exe não têm console: manda os erros para um arquivo de log
if sys.stdout is None or sys.stderr is None:
    _log = open(DATA / "log.txt", "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = _log


# ---------------------------------------------------------------- configuração

def load_config():
    cfg = {}
    if CONFIG_PATH.exists():
        try:
            cfg = json.loads(CONFIG_PATH.read_text("utf-8"))
        except Exception:
            cfg = {}
    defaults = {
        "porta": 8765,
        "chave": secrets.token_urlsafe(9),
        "pasta_recebidos": str(Path.home() / "Downloads" / APP),
        "notificar": True,
    }
    changed = False
    for k, v in defaults.items():
        if k not in cfg or cfg[k] in (None, ""):
            cfg[k] = v
            changed = True
    if changed:
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), "utf-8")
    return cfg


CFG = load_config()
PORT = int(CFG["porta"])
KEY = CFG["chave"]
RECV = Path(CFG["pasta_recebidos"])
RECV.mkdir(parents=True, exist_ok=True)
SHARED.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- rede

def local_ips():
    """IPs IPv4 da rede local, o da rota padrão primeiro."""
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))  # não envia nada, só escolhe a interface
        ips.append(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips:
                ips.append(ip)
    except OSError:
        pass

    def private(ip):
        return ip.startswith("192.168.") or ip.startswith("10.") or re.match(r"^172\.(1[6-9]|2\d|3[01])\.", ip)

    return [ip for ip in ips if private(ip)] or ips or ["127.0.0.1"]


# ---------------------------------------------------------------- nomes de arquivo

INVALID = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def fix_text(s):
    """Cabeçalhos chegam como latin-1; o Atalho manda UTF-8. Também aceita %XX."""
    if not s:
        return ""
    try:
        s = s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return urllib.parse.unquote(s).strip()


def clean_name(name):
    name = INVALID.sub("_", os.path.basename(name.replace("\\", "/"))).strip(" .")
    stem = name.split(".")[0].upper()
    if stem in RESERVED:
        name = "_" + name
    if len(name) > 180:
        root, ext = os.path.splitext(name)
        name = root[: 180 - len(ext)] + ext
    return name


def sniff_ext(head):
    if head.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if head.startswith(b"\x89PNG"):
        return ".png"
    if head.startswith(b"GIF8"):
        return ".gif"
    if head.startswith(b"%PDF"):
        return ".pdf"
    if head.startswith(b"PK\x03\x04"):
        return ".zip"
    if head[4:8] == b"ftyp":
        brand = head[8:12]
        if brand in (b"heic", b"heix", b"hevc", b"heim", b"heis", b"mif1", b"msf1"):
            return ".heic"
        if brand == b"qt  ":
            return ".mov"
        if brand in (b"M4A ", b"M4B "):
            return ".m4a"
        return ".mp4"
    if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
        return ".webp"
    return ""


def unique_path(folder, name):
    path = folder / name
    root, ext = os.path.splitext(name)
    n = 2
    while path.exists():
        path = folder / f"{root} ({n}){ext}"
        n += 1
    return path


# ---------------------------------------------------------------- avisos para o app

# o app.py preenche estes ganchos: on_received(lista de nomes) e on_quit()
on_received = None
on_quit = None

_pending = []
_pending_lock = threading.Lock()
_timer = None


def _flush():
    global _timer
    with _pending_lock:
        names, _pending[:] = list(_pending), []
        _timer = None
    if names and on_received:
        try:
            on_received(names)
        except Exception as e:
            print("Aviso falhou:", e)


def notify(name):
    """Junta arquivos que chegam em sequência numa notificação só."""
    global _timer
    if not CFG.get("notificar", True):
        return
    with _pending_lock:
        _pending.append(name)
        if _timer:
            _timer.cancel()
        _timer = threading.Timer(1.5, _flush)
        _timer.daemon = True
        _timer.start()


# ---------------------------------------------------------------- estado

RECEIVED = []  # [{id, nome, tamanho, quando, caminho}]
RECEIVED_LOCK = threading.Lock()
_next_id = [1]


def add_received(path, size):
    with RECEIVED_LOCK:
        item = {"id": _next_id[0], "nome": path.name, "tamanho": size,
                "quando": time.time(), "caminho": str(path)}
        _next_id[0] += 1
        RECEIVED.insert(0, item)
        del RECEIVED[200:]
    return item


def shared_files():
    files = [p for p in SHARED.iterdir() if p.is_file() and not p.name.endswith(".part")]
    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
    return [{"nome": p.name, "tamanho": p.stat().st_size} for p in files]


# ---------------------------------------------------------------- servidor

class Handler(http.server.BaseHTTPRequestHandler):
    server_version = "iDropWin/1.0"
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        print(time.strftime("%H:%M:%S"), self.client_address[0], fmt % args)

    def log_request(self, code="-", size="-"):
        # o painel consulta o estado a cada 1,5 s: só registra erros
        if str(code).isdigit() and int(code) >= 400:
            super().log_request(code, size)

    # -- respostas

    def send_bytes(self, data, ctype="application/octet-stream", status=200, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def send_json(self, obj, status=200):
        self.send_bytes(json.dumps(obj, ensure_ascii=False).encode("utf-8"),
                        "application/json; charset=utf-8", status)

    def send_page(self, name):
        path = WEB / name
        ctype = mimetypes.guess_type(name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype.endswith("javascript"):
            ctype += "; charset=utf-8"
        self.send_bytes(path.read_bytes(), ctype)

    def fail(self, status, msg):
        self.close_connection = True
        self.send_json({"ok": False, "erro": msg}, status)

    # -- quem está pedindo

    @property
    def query(self):
        return urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)

    def q(self, name, default=""):
        return self.query.get(name, [default])[0]

    def is_local(self):
        """Painel do PC: só do próprio computador, pelo endereço localhost."""
        if self.client_address[0] not in ("127.0.0.1", "::1"):
            return False
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]")
        return host in ("localhost", "127.0.0.1", "::1")

    def is_local_action(self):
        # o cabeçalho próprio impede que outro site no navegador do PC dispare ações aqui
        return self.is_local() and self.headers.get("X-Drop") == "1"

    def has_key(self):
        given = self.q("k") or self.headers.get("X-Chave", "")
        return hmac.compare_digest(given.encode(), KEY.encode())

    # -- corpo da requisição (Content-Length ou chunked), em pedaços

    def body_chunks(self):
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            while True:
                line = self.rfile.readline(65537)
                size = int(line.split(b";")[0].strip() or b"0", 16)
                if size == 0:
                    while self.rfile.readline(65537) not in (b"\r\n", b"\n", b""):
                        pass
                    return
                left = size
                while left:
                    data = self.rfile.read(min(CHUNK, left))
                    if not data:
                        raise ConnectionError("conexão caiu no meio do envio")
                    left -= len(data)
                    yield data
                self.rfile.readline()
        else:
            left = int(self.headers.get("Content-Length") or 0)
            while left:
                data = self.rfile.read(min(CHUNK, left))
                if not data:
                    raise ConnectionError("conexão caiu no meio do envio")
                left -= len(data)
                yield data

    def save_body(self, folder, name, ext=""):
        """Grava o corpo num .part e renomeia no fim. Devolve (caminho, bytes)."""
        tmp = folder / f".recebendo-{secrets.token_hex(6)}.part"
        size, head = 0, b""
        try:
            with open(tmp, "wb") as f:
                for data in self.body_chunks():
                    if len(head) < 32:
                        head += data[:32]
                    f.write(data)
                    size += len(data)
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
        if size == 0:
            tmp.unlink(missing_ok=True)
            return None, 0
        name = clean_name(name)
        ext = clean_name(ext).lstrip(".")
        if not name:
            name = "iPhone " + time.strftime("%Y-%m-%d %H-%M-%S")
        if ext and not name.lower().endswith("." + ext.lower()):
            name = f"{name}.{ext}"
        if not os.path.splitext(name)[1]:
            name += sniff_ext(head)
        final = unique_path(folder, name)
        os.replace(tmp, final)
        return final, size

    # -- rotas

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        path = urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)

        if path in ("/assets/qr.js", "/assets/estilo.css"):
            return self.send_page(path.split("/")[-1])
        if path == "/favicon.ico":
            return self.send_bytes(ICON.read_bytes(), "image/x-icon")

        # painel do PC
        if path in ("/pc", "/pc/"):
            if not self.is_local():
                return self.fail(403, "O painel só abre no próprio PC.")
            return self.send_page("pc.html")
        if path == "/api/estado":
            if not self.is_local():
                return self.fail(403, "Só no PC.")
            with RECEIVED_LOCK:
                recebidos = list(RECEIVED)
            return self.send_json({
                "porta": PORT, "chave": KEY, "ips": local_ips(),
                "computador": socket.gethostname(), "pasta": str(RECV),
                "recebidos": recebidos, "compartilhados": shared_files(),
            })

        # página do iPhone
        if path == "/":
            if not self.has_key():
                return self.send_page("sem-chave.html")
            return self.send_page("iphone.html")
        if path == "/api/arquivos":
            if not self.has_key():
                return self.fail(403, "Chave inválida.")
            return self.send_json({"arquivos": shared_files()})
        if path.startswith("/baixar/"):
            if not self.has_key():
                return self.fail(403, "Chave inválida.")
            name = clean_name(path[len("/baixar/"):])
            file = SHARED / name
            if not name or not file.is_file():
                return self.fail(404, "Arquivo não encontrado.")
            return self.send_file(file)
        if path == "/ping":
            return self.send_json({"ok": True})

        return self.fail(404, "Não encontrado.")

    def send_file(self, file):
        size = file.stat().st_size
        ctype = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        quoted = urllib.parse.quote(file.name)
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quoted}")
        self.end_headers()
        if self.command == "HEAD":
            return
        with open(file, "rb") as f:
            while data := f.read(CHUNK):
                self.wfile.write(data)

    def do_POST(self):
        path = urllib.parse.urlsplit(self.path).path
        try:
            # iPhone -> PC (página do iPhone ou Atalho)
            if path == "/upload":
                if not self.has_key():
                    return self.fail(403, "Chave inválida. Confira o endereço no Atalho.")
                name = fix_text(self.q("nome") or self.q("name") or self.headers.get("X-Filename", ""))
                ext = fix_text(self.q("ext") or self.headers.get("X-Ext", ""))
                saved, size = self.save_body(RECV, name, ext)
                if not saved:
                    return self.fail(400, "Nenhum arquivo veio no envio.")
                item = add_received(saved, size)
                notify(saved.name)
                print("Recebido:", saved, size, "bytes")
                return self.send_json({"ok": True, "nome": item["nome"], "tamanho": size})

            # ações do painel do PC
            if not self.is_local_action():
                return self.fail(403, "Só no PC.")
            if path == "/api/compartilhar":
                name = fix_text(self.q("nome"))
                if not clean_name(name):
                    return self.fail(400, "Falta o nome do arquivo.")
                saved, size = self.save_body(SHARED, name)
                if not saved:
                    return self.fail(400, "Arquivo vazio.")
                return self.send_json({"ok": True, "nome": saved.name})
            if path == "/api/remover":
                file = SHARED / clean_name(fix_text(self.q("nome")))
                if file.is_file():
                    file.unlink()
                return self.send_json({"ok": True})
            if path == "/api/abrir-pasta":
                os.startfile(RECV)
                return self.send_json({"ok": True})
            if path == "/api/mostrar":
                with RECEIVED_LOCK:
                    item = next((r for r in RECEIVED if str(r["id"]) == self.q("id")), None)
                if item and Path(item["caminho"]).exists():
                    subprocess.Popen(["explorer", "/select,", item["caminho"]])
                else:
                    os.startfile(RECV)
                return self.send_json({"ok": True})
            if path == "/api/desligar":
                self.send_json({"ok": True})
                if on_quit:
                    on_quit()
                else:
                    threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
            return self.fail(404, "Não encontrado.")
        except (ConnectionError, ValueError) as e:
            return self.fail(400, str(e))


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = False

    def handle_error(self, request, client_address):
        # conexão fechada do outro lado (janela fechada, iPhone saiu do Wi-Fi): não é erro
        if isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            return
        super().handle_error(request, client_address)


def dashboard_url():
    return f"http://localhost:{PORT}/pc"


def start():
    """Abre a porta. Lança OSError se ela estiver ocupada."""
    httpd = Server(("0.0.0.0", PORT), Handler)
    print(f"{APP} na porta {PORT}. Endereços:", ", ".join(local_ips()))
    return httpd
