"""Peças de tela que o tkinter não tem prontas: área com rolagem e editor de curva."""
import tkinter as tk
from tkinter import ttk

from mapeamento import RETA, interpolar
from tema import AZUL, BORDA, CAMPO, CARTAO, CINZA, FONTE, FUNDO, LARANJA, caixa, circulo, desenho, tudo


class Rolagem(ttk.Frame):
    """Aba que rola quando o conteúdo não cabe. Monte a tela dentro de .dentro."""

    def __init__(self, pai):
        super().__init__(pai)
        self._tela = tk.Canvas(self, bg=FUNDO, highlightthickness=0, width=100, height=100,
                               yscrollincrement=1)
        self._barra = ttk.Scrollbar(self, orient="vertical", command=self._tela.yview)
        self._tela.config(yscrollcommand=self._barra.set)
        self._barra.pack(side="right", fill="y", padx=(6, 0))
        self._tela.pack(side="left", fill="both", expand=True)
        self.dentro = ttk.Frame(self._tela, padding=(0, 10))
        janela = self._tela.create_window(0, 0, window=self.dentro, anchor="nw")
        self._tela.bind("<Configure>", lambda e: self._tela.itemconfig(janela, width=e.width))
        self.dentro.bind("<Configure>", lambda _e: self._tela.config(scrollregion=self._tela.bbox("all")))

    @property
    def posicao(self):
        return self._tela.yview()[0]

    def ir_para(self, posicao):
        self.update_idletasks()
        self._tela.yview_moveto(posicao)

    def rolar(self, passos):
        if self._tela.yview() != (0.0, 1.0):
            self._tela.yview_scroll(passos * 60, "units")


class EditorCurva(tk.Canvas):
    """Curva com cinco pontos que sobem e descem com o mouse. A bolinha mostra o pedal ou o volante.

    A linha laranja é o resultado, quando outros ajustes ainda entram depois da curva.
    """
    LARGURA, ALTURA, MARGEM = 492, 190, 16
    PEGAR = 22  # distância, em pixels, para o mouse pegar um ponto

    def __init__(self, pai, mudou, soltou):
        """mudou(pontos): o mouse arrastou um ponto; quem recebe deve chamar mostrar(). soltou(): acabou."""
        super().__init__(pai, width=self.LARGURA, height=self.ALTURA, bg=FUNDO, highlightthickness=0)
        self._mudou, self._soltou = mudou, soltou
        self._pontos, self._ligada, self._pego = list(RETA), False, None
        self._imagens = [
            desenho(24, 24, (tudo, FUNDO), (caixa(0, 0, 24, 24, 10), CARTAO), espelhar=True,
                    tamanho=(self.LARGURA, self.ALTURA)),
            desenho(16, 16, (circulo(8, 8, 7), "#ffffff"), (circulo(8, 8, 5), AZUL), espelhar=True),
            desenho(16, 16, (circulo(8, 8, 6), BORDA), espelhar=True),
            desenho(12, 12, (circulo(6, 6, 5), LARANJA), espelhar=True)]
        self.create_image(0, 0, image=self._imagens[0], anchor="nw")
        for p in (0, *RETA):
            (x, y0), (_, y1) = self._lugar(p, 0), self._lugar(p, 100)
            self.create_line(x, y0, x, y1, fill=CAMPO)
            (x0, y), (x1, _) = self._lugar(0, p), self._lugar(100, p)
            self.create_line(x0, y, x1, y, fill=CAMPO)
        self.create_line(*self._lugar(0, 0), *self._lugar(100, 100), fill=BORDA, dash=(4, 4))
        self._linha = self.create_line(0, 0, 0, 0, width=2)
        self._resultado = self.create_line(0, 0, 0, 0, width=3, fill=LARANJA, state="hidden")
        self._final = None
        self._bolas = [self.create_image(0, 0) for _ in RETA]
        self._valores = [self.create_text(0, 0, fill=CINZA, font=(FONTE, 8)) for _ in RETA]
        self._agora = self.create_image(0, 0, image=self._imagens[3], state="hidden")
        self._numero = self.create_text(self.LARGURA - 26, self.ALTURA - 28, anchor="e", fill=CINZA,
                                        font=(FONTE, 9))
        self.bind("<Button-1>", self._pegar)
        self.bind("<B1-Motion>", self._arrastar)
        self.bind("<ButtonRelease-1>", self._largar)

    def _lugar(self, x, y):
        m = self.MARGEM
        return m + x / 100 * (self.LARGURA - 2 * m), self.ALTURA - m - y / 100 * (self.ALTURA - 2 * m)

    def _tracar(self, linha, funcao):
        pontos = [self._lugar(t * 2, 100 * funcao(t / 50)) for t in range(51)]
        self.coords(linha, *(v for ponto in pontos for v in ponto))

    def mostrar(self, pontos, ligada, final=None):
        """final: função que diz o resultado de uma entrada, de 0 a 1. Sem ela, vale a própria curva."""
        self._pontos, self._ligada, self._final = pontos, ligada, final
        self.itemconfig(self._linha, fill=AZUL if ligada else BORDA)
        self._tracar(self._linha, lambda t: interpolar(pontos, t))
        self.itemconfig(self._resultado, state="normal" if final else "hidden")
        if final:
            self._tracar(self._resultado, final)
        for bola, valor, x, y in zip(self._bolas, self._valores, RETA, pontos):
            px, py = self._lugar(x, y)
            self.coords(bola, px, py)
            self.itemconfig(bola, image=self._imagens[1 if ligada else 2])
            self.coords(valor, px + (14 if x < 100 else -14), py + 12)
            self.itemconfig(valor, text=y if ligada else "")

    def marcar(self, entrada):
        """Mostra onde o pedal ou o volante está agora, de 0 a 1."""
        saida = self._final(entrada) if self._final \
            else interpolar(self._pontos, entrada) if self._ligada else entrada
        self.coords(self._agora, *self._lugar(entrada * 100, saida * 100))
        self.itemconfig(self._agora, state="normal" if entrada > 0 else "hidden")
        self.itemconfig(self._numero, text=f"{entrada:.0%} → {saida:.0%}")

    def _pegar(self, evento):
        if self._ligada:
            perto = min(range(len(RETA)), key=lambda i: abs(self._lugar(RETA[i], 0)[0] - evento.x))
            if abs(self._lugar(RETA[perto], 0)[0] - evento.x) <= self.PEGAR:
                self._pego = perto
                self._arrastar(evento)

    def _arrastar(self, evento):
        if self._pego is None:
            return
        i, m = self._pego, self.MARGEM
        y = round((self.ALTURA - m - evento.y) / (self.ALTURA - 2 * m) * 100)
        # Um ponto nunca passa dos vizinhos: apertar mais tem que dar igual ou mais, nunca menos
        abaixo = self._pontos[i - 1] if i else 0
        acima = self._pontos[i + 1] if i + 1 < len(self._pontos) else 100
        novos = list(self._pontos)
        novos[i] = max(abaixo, min(acima, y))
        self._mudou(novos)

    def _largar(self, _evento):
        if self._pego is not None:
            self._pego = None
            self._soltou()
