"""Marcha atual por cima do jogo, em uma janelinha que não recebe cliques nem foco."""
import tkinter as tk

import dispositivos as disp

CANTOS = ("sup_esq", "sup_dir", "inf_esq", "inf_dir")
BRANCO, VERMELHO, AMARELO = "#ffffff", "#ff6b5e", "#ffd34d"


class Overlay(tk.Toplevel):
    LADO, MARGEM = 84, 32
    VAZIO = "#010203"  # esta cor fica totalmente transparente

    def __init__(self, pai):
        super().__init__(pai, bg=self.VAZIO)
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True, "-transparentcolor", self.VAZIO, "-alpha", 0.75)
        self._tela = tk.Canvas(self, width=self.LADO, height=self.LADO, bg=self.VAZIO,
                               highlightthickness=0)
        self._tela.pack()
        a, b, r = 2, self.LADO - 2, 18
        self._tela.create_polygon(a + r, a, b - r, a, b, a, b, a + r, b, b - r, b, b, b - r, b,
                                  a + r, b, a, b, a, b - r, a, a + r, a, a, smooth=True, fill="#111827")
        self._letra = self._tela.create_text(self.LADO // 2, self.LADO // 2,
                                             font=("Segoe UI", 38, "bold"))
        self._atual = None
        self.update_idletasks()
        disp.ignorar_mouse(self.winfo_id())

    def mostrar(self, texto, cor, canto):
        if (texto, cor, canto) == self._atual:
            return
        if self._atual is None or self._atual[2] != canto:
            vertical, horizontal = canto.split("_")
            x = self.MARGEM if horizontal == "esq" else self.winfo_screenwidth() - self.LADO - self.MARGEM
            y = self.MARGEM if vertical == "sup" else self.winfo_screenheight() - self.LADO - self.MARGEM
            self.geometry(f"+{x}+{y}")
        self._tela.itemconfig(self._letra, text=texto, fill=cor)
        if self._atual is None:
            self.deiconify()
        self._atual = texto, cor, canto

    def esconder(self):
        if self._atual is not None:
            self._atual = None
            self.withdraw()
