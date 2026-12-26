"""Desenho do volante e dos pedais na aba Dirigir. É a logo do app, girando junto com o volante."""
import math
import tkinter as tk

from tema import (AZUL, CAMPO, CARTAO, CINZA, FONTE, FUNDO, LARANJA, TEXTO, VERDE, VERMELHO, anel, caixa,
                  circulo, desenho, fora, misturar, tudo)

# Medidas da logo (docs/img/logo.svg), com o centro do volante em 0, 0.
ARO, LARGURA_ARO = 172, 44
DENTRO = ARO - LARGURA_ARO / 2
_CONTROLE = (  # curvas do contorno: início e, para cada trecho, dois pontos de apoio e o fim
    (92, 236), ((128, 214), (160, 200), (196, 200)), ((212, 200), (218, 210), (232, 210)),
    ((248, 210), (264, 210), (280, 210)), ((294, 210), (300, 200), (316, 200)),
    ((352, 200), (384, 214), (420, 236)), ((417, 267), (415, 299), (412, 330)),
    ((404, 366), (386, 392), (360, 400)), ((340, 392), (330, 366), (318, 344)),
    ((308, 326), (298, 318), (280, 318)), ((264, 318), (248, 318), (232, 318)),
    ((214, 318), (204, 326), (194, 344)), ((182, 366), (172, 392), (152, 400)),
    ((126, 392), (108, 366), (100, 330)), ((97, 299), (95, 267), (92, 236)))
_CRUZ = ((-88, -20), (-64, -20), (-64, 0), (-44, 0), (-44, 24), (-64, 24), (-64, 44), (-88, 44),
         (-88, 24), (-108, 24), (-108, 0), (-88, 0))
_BOTOES = ((76, -20), (108, 12), (76, 44), (44, 12))


def _contorno():
    """Pontos do controle, sem passar do lado de dentro do aro."""
    pontos, inicio = [], _CONTROLE[0]
    for a, b, fim in _CONTROLE[1:]:
        for t in (i / 6 for i in range(6)):
            x, y = (((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * q + 3 * (1 - t) * t * t * r + t ** 3 * s) - 256
                    for p, q, r, s in zip(inicio, a, b, fim))
            passou = max(1, math.hypot(x, y) / DENTRO)
            pontos.append((x / passou, y / passou))
        inicio = fim
    return pontos


def _marca():
    """Faixa laranja no alto do aro, com uma folga para não serrilhar a borda dele."""
    angulos = [math.radians(-90 + 10 * i / 4) for i in range(-4, 5)]
    return [(r * math.cos(a), r * math.sin(a))
            for r, lista in ((ARO + 20, angulos), (ARO - 20, angulos[::-1])) for a in lista]


class VolanteDesenhado:
    """O volante da logo dentro de um Canvas, em cima de uma área lisa da cor `fundo`."""

    def __init__(self, tela, cx, cy, raio, fundo):
        self._tela, self._centro, self._fundo, self._visto = tela, (cx, cy), fundo, (None, None)
        k = self._escala = raio / ARO  # raio: até o meio do aro
        lado = 2 * math.ceil((ARO + LARGURA_ARO / 2) * k) + 4
        self._imagens = [
            desenho(lado, lado, (tudo, fundo), (anel(lado / 2, lado / 2, raio, LARGURA_ARO * k), TEXTO),
                    espelhar=True),
            desenho(12, 12, (circulo(6, 6, 13 * k), "#ffffff"))]
        aro, bolinha = self._imagens
        tela.create_image(cx, cy, image=aro)
        self._controle = tela.create_polygon(0, 0, 0, 0)
        self._cruz = tela.create_polygon(0, 0, 0, 0, fill="#ffffff")
        marca = tela.create_polygon(0, 0, 0, 0, fill=LARANJA)
        self._bolas = [tela.create_image(0, 0, image=bolinha) for _ in _BOTOES]
        self._formas = [(self._controle, _contorno()), (self._cruz, _CRUZ), (marca, _marca())]

    def mostrar(self, graus, ligado):
        """graus: giro real do volante, positivo para a direita."""
        antes, self._visto = self._visto, (round(graus), ligado)
        if antes[1] != ligado:
            cor = "#3b82f6" if ligado else "#4a5d85"
            # Contorno com a cor do meio: disfarça o serrilhado, que o Tk não suaviza sozinho
            self._tela.itemconfig(self._controle, fill=cor, outline=misturar(cor, self._fundo, 0.5))
            self._tela.itemconfig(self._cruz, outline=misturar(cor, "#ffffff", 0.5))
        if antes[0] != round(graus):
            self._girar(math.radians(graus))

    def _girar(self, angulo):
        cx, cy = self._centro
        c, s = math.cos(angulo) * self._escala, math.sin(angulo) * self._escala

        def girado(pontos):
            return [v for x, y in pontos for v in (cx + x * c - y * s, cy + x * s + y * c)]
        for item, pontos in self._formas:
            self._tela.coords(item, *girado(pontos))
        for bola, ponto in zip(self._bolas, _BOTOES):
            self._tela.coords(bola, *girado([ponto]))


def em_graus(graus):
    return f"{round(graus)}°"


class Painel(tk.Canvas):
    LARGURA, ALTURA = 512, 240
    COLUNAS = (206, 102, 102, 102)  # volante e os três pedais; os botões de baixo seguem as mesmas
    RAIO = 82                       # do volante, até o meio do aro
    TOPO, BASE, LADO = 28, 182, 38  # das barras dos pedais

    def __init__(self, pai, pedais):
        super().__init__(pai, width=self.LARGURA, height=self.ALTURA, bg=FUNDO, highlightthickness=0)
        self._visto = {}
        self._imagens = [
            desenho(24, 24, (tudo, FUNDO), (caixa(0, 0, 24, 24, 12), CARTAO), espelhar=True,
                    tamanho=(self.LARGURA, self.ALTURA)),
            desenho(20, 20, (fora(caixa(0, 0, 20, 20, 7)), CARTAO), espelhar=True,
                    tamanho=(self.LADO, self.BASE - self.TOPO))]
        fundo, moldura = self._imagens
        self.create_image(0, 0, image=fundo, anchor="nw")
        cx = self.COLUNAS[0] / 2
        self._volante = VolanteDesenhado(self, cx, 107, self.RAIO, CARTAO)
        self._angulo = self.create_text(cx, 218, fill=CINZA, font=(FONTE, 10))

        self._barras = {}
        x = self.COLUNAS[0]
        for (nome, rotulo), largura, cor in zip(pedais.items(), self.COLUNAS[1:], (VERDE, VERMELHO, AZUL)):
            meio = x + largura // 2
            e, d = meio - self.LADO // 2, meio + self.LADO // 2
            self.create_rectangle(e, self.TOPO, d, self.BASE, fill=CAMPO, width=0)
            nivel = self.create_rectangle(e, self.BASE, d, self.BASE, fill=cor, width=0)
            self.create_image(e, self.TOPO, image=moldura, anchor="nw")
            numero = self.create_text(meio, 197, fill=CINZA, font=(FONTE, 9))
            self.create_text(meio, 218, fill=TEXTO, font=(FONTE, 9), text=rotulo)
            self._barras[nome] = nivel, numero, e, d
            x += largura
        self.mostrar(0, dict.fromkeys(pedais, 0), False)

    def _mudou(self, chave, valor):
        antes, self._visto[chave] = self._visto.get(chave), valor
        return antes != valor

    def mostrar(self, graus, pedais, ligado):
        """graus: giro real do volante, positivo para a direita. pedais: {nome: 0..1}."""
        self._volante.mostrar(graus, ligado)
        if self._mudou("graus", round(graus)):
            self.itemconfig(self._angulo, text=em_graus(graus))
        for nome, valor in pedais.items():
            nivel, numero, e, d = self._barras[nome]
            if self._mudou(nome, round(valor * 100)):
                self.coords(nivel, e, self.BASE - valor * (self.BASE - self.TOPO), d, self.BASE)
                self.itemconfig(nivel, state="normal" if valor else "hidden")
                self.itemconfig(numero, text=f"{valor:.0%}")
