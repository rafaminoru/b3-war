"""
B3 War BI — Launcher
Inicia o servidor Next.js, abre o browser e gerencia o ciclo de vida.
Prioridade de UI: system tray (pystray) → janela tkinter (built-in).
"""

import os
import signal
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

FRONTEND_DIR = Path(__file__).parent / "frontend"
PORT = 3000
URL = f"http://localhost:{PORT}"


# ---------------------------------------------------------------------------
# Re-lança com pythonw para suprimir a janela de console no Windows
# ---------------------------------------------------------------------------
def _relaunch_windowless() -> None:
    if os.name != "nt":
        return
    exe = sys.executable
    if "pythonw" in exe.lower():
        return
    pythonw = exe.replace("python.exe", "pythonw.exe").replace("Python.exe", "pythonw.exe")
    if os.path.exists(pythonw):
        subprocess.Popen(
            [pythonw] + sys.argv,
            creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW,
        )
        sys.exit(0)


# ---------------------------------------------------------------------------
# Instalação silenciosa de dependências opcionais
# ---------------------------------------------------------------------------
def _try_install_tray_deps() -> None:
    try:
        import pystray  # noqa: F401
        from PIL import Image  # noqa: F401
    except ImportError:
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "pystray", "Pillow", "-q",
             "--disable-pip-version-check"],
            capture_output=True,
        )


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------
def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(("localhost", port)) == 0


def _kill_tree(pid: int) -> None:
    """Encerra processo e todos os filhos (necessário no Windows com shell=True)."""
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(pid)],
            capture_output=True,
        )
    else:
        os.killpg(os.getpgid(pid), signal.SIGTERM)


def _make_tray_icon():
    """Gera ícone de gráfico de barras 64×64 via PIL."""
    from PIL import Image, ImageDraw
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Círculo indigo
    d.ellipse([0, 0, size - 1, size - 1], fill="#4f46e5")
    # Quatro barras brancas simulando gráfico BI
    bars = [
        (10, 44, 20, 52),
        (24, 34, 34, 52),
        (38, 22, 48, 52),
        (52, 38, 62, 52),
    ]
    for bar in bars:
        d.rectangle(bar, fill="white")
    return img


# ---------------------------------------------------------------------------
# Núcleo do launcher
# ---------------------------------------------------------------------------
class Launcher:
    def __init__(self):
        self._process: subprocess.Popen | None = None
        self._ready = False
        self._tray = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Servidor
    # ------------------------------------------------------------------
    def start(self) -> None:
        if is_port_open(PORT):
            self._ready = True
            webbrowser.open(URL)
            return

        kwargs: dict = {"cwd": FRONTEND_DIR, "shell": True}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
        else:
            kwargs["start_new_session"] = True

        self._process = subprocess.Popen("npm run dev", **kwargs)
        threading.Thread(target=self._wait_ready, daemon=True).start()

    def _wait_ready(self) -> None:
        for _ in range(120):
            if is_port_open(PORT):
                self._ready = True
                webbrowser.open(URL)
                if self._tray:
                    self._tray.title = "B3 War BI  ✅  localhost:3000"
                self._monitor_process()
                return
            time.sleep(1)

    def _monitor_process(self) -> None:
        """Encerra o launcher quando o Next.js for derrubado pelo frontend."""
        if self._process is None:
            return
        self._process.wait()  # bloqueia até o processo morrer
        # Processo morreu — encerra o launcher sem pedir confirmação
        with self._lock:
            if self._tray:
                self._tray.stop()
        os._exit(0)

    # ------------------------------------------------------------------
    # Ações de UI
    # ------------------------------------------------------------------
    def open_browser(self, *_) -> None:
        webbrowser.open(URL)

    def stop(self, confirmed: bool = False) -> None:
        if not confirmed:
            if not self._confirm_stop():
                return
        with self._lock:
            if self._process and self._process.poll() is None:
                _kill_tree(self._process.pid)
            if self._tray:
                self._tray.stop()
        os._exit(0)

    @staticmethod
    def _confirm_stop() -> bool:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        resp = messagebox.askyesno(
            "Encerrar B3 War BI",
            "Deseja encerrar o servidor?\n\nO dashboard ficará indisponível até\nvocê iniciar novamente.",
            parent=root,
        )
        root.destroy()
        return resp

    # ------------------------------------------------------------------
    # System tray (pystray)
    # ------------------------------------------------------------------
    def run_tray(self) -> None:
        import pystray

        menu = pystray.Menu(
            pystray.MenuItem(
                "Abrir no navegador",
                self.open_browser,
                default=True,
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Fechar servidor", self._tray_stop),
        )
        self._tray = pystray.Icon(
            "B3 War BI",
            _make_tray_icon(),
            "B3 War BI  ⏳  Iniciando...",
            menu,
        )
        self._tray.run()

    def _tray_stop(self, *_) -> None:
        # Callbacks do pystray rodam em thread auxiliar; abre tkinter ali mesmo
        threading.Thread(target=self.stop, daemon=True).start()

    # ------------------------------------------------------------------
    # Fallback: janela tkinter flutuante
    # ------------------------------------------------------------------
    def run_tkinter(self) -> None:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.title("B3 War BI")
        root.geometry("320x160")
        root.resizable(False, False)
        root.configure(bg="#f1f5f9")
        root.attributes("-topmost", False)

        # Cabeçalho
        header = tk.Frame(root, bg="#4f46e5", height=40)
        header.pack(fill=tk.X)
        tk.Label(
            header, text="  📊  B3 War BI", bg="#4f46e5", fg="white",
            font=("Segoe UI", 11, "bold"), anchor="w",
        ).pack(side=tk.LEFT, padx=8, pady=8)

        # Status
        status_var = tk.StringVar(value="⏳  Iniciando servidor...")
        status_lbl = tk.Label(
            root, textvariable=status_var, bg="#f1f5f9",
            fg="#6b7280", font=("Segoe UI", 10),
        )
        status_lbl.pack(pady=(16, 6))

        # Botões
        btn_frame = tk.Frame(root, bg="#f1f5f9")
        btn_frame.pack()

        btn_open = tk.Button(
            btn_frame, text="🌐  Abrir no navegador",
            command=self.open_browser,
            state=tk.DISABLED,
            bg="#4f46e5", fg="white", activebackground="#4338ca",
            relief=tk.FLAT, padx=14, pady=6,
            font=("Segoe UI", 10, "bold"), cursor="hand2",
            bd=0,
        )
        btn_open.pack(side=tk.LEFT, padx=(0, 8))

        def ask_close():
            if messagebox.askyesno(
                "Encerrar B3 War BI",
                "Deseja encerrar o servidor?\n\nO dashboard ficará indisponível até\nvocê iniciar novamente.",
                parent=root,
            ):
                self.stop(confirmed=True)

        btn_stop = tk.Button(
            btn_frame, text="⏹  Encerrar",
            command=ask_close,
            bg="#ef4444", fg="white", activebackground="#dc2626",
            relief=tk.FLAT, padx=14, pady=6,
            font=("Segoe UI", 10), cursor="hand2",
            bd=0,
        )
        btn_stop.pack(side=tk.LEFT)

        # Rodapé
        tk.Label(
            root, text="localhost:3000", bg="#f1f5f9",
            fg="#94a3b8", font=("Segoe UI", 8),
        ).pack(side=tk.BOTTOM, pady=6)

        # Intercepta o X da janela
        root.protocol("WM_DELETE_WINDOW", ask_close)

        # Polling de status
        def _poll():
            if self._ready:
                status_var.set("✅  Servidor rodando — localhost:3000")
                status_lbl.config(fg="#16a34a")
                btn_open.config(state=tk.NORMAL)
            else:
                root.after(1000, _poll)

        root.after(1000, _poll)
        root.mainloop()


# ---------------------------------------------------------------------------
# Ponto de entrada
# ---------------------------------------------------------------------------
def main() -> None:
    _relaunch_windowless()
    _try_install_tray_deps()

    launcher = Launcher()
    launcher.start()

    try:
        import pystray  # noqa: F401
        from PIL import Image  # noqa: F401
        launcher.run_tray()
    except ImportError:
        launcher.run_tkinter()


if __name__ == "__main__":
    main()
