"""Informações por cima do jogo, em uma janelinha que não recebe cliques nem foco."""
import math
import tkinter as tk
from typing import NamedTuple

import dispositivos as disp
from painel import VolanteDesenhado, em_graus
from tema import AZUL, CINZA, FONTE, VERDE, anel, caixa, desenho, fora, misturar, tudo

# "inf_livre" é o lugar escolhido nas réguas; com esse nome, a 1.2.0 ainda abre a mesma config
CANTOS = ("sup_esq", "sup_meio", "sup_dir", "inf_esq", "inf_meio", "inf_dir", "inf_livre")
TEMAS = ("digital", "analogico")
BRANCO, VERMELHO, AMARELO = "#ffffff", "#ff6b5e", "#ffd34d"
FUNDO, TRILHO = "#111827", "#2a3650"
PEDAIS = {"acelerador": VERDE, "freio": VERMELHO, "embreagem": AZUL}
# Luzes, com o símbolo e a cor de quando acendem.
LUZES = {"freio_mao": ("P", VERMELHO), "recusada": ("✕", AMARELO), "ativo": ("ON", VERDE)}
# Na ordem em que aparecem, com a largura de cada um nos dois temas.
ITENS = {"volante": (84, 84), "angulo": (84, 84), "marcha": (84, 84), "acelerador": (42, 84),
         "freio": (42, 84), "embreagem": (42, 84), "latencia": (58, 58), **dict.fromkeys(LUZES, (0, 0))}


class Dados(NamedTuple):
    """O que o overlay mostra. Pedais e direção já vêm de 0 a 1 e de -1 a 1."""
    marcha: str = "N"
    cor: str = BRANCO
    graus: float = 0.0
    direcao: float = 0.0
    acelerador: float = 0.0
    freio: float = 0.0
    embreagem: float = 0.0
    freio_mao: bool = False
    recusada: bool = False
    ativo: bool = False
    latencia: float = 0.0


class Aparencia(NamedTuple):
    itens: tuple = ("marcha",)
    tema: str = "digital"
    canto: str = "inf_dir"
    x: float = 50
    y: float = 90
    tamanho: float = 100
    opacidade: float = 75


class Overlay(tk.Toplevel):
    ALTURA, MARGEM = 84, 32
    VAZIO = "#010203"  # esta cor fica totalmente transparente

    def __init__(self, pai):
        super().__init__(pai, bg=self.VAZIO)
        self.withdraw()
        self.overrideredirect(True)
        self.attributes("-topmost", True, "-transparentcolor", self.VAZIO)
        self._tela = tk.Canvas(self, bg=self.VAZIO, highlightthickness=0)
        self._tela.pack()
        self._desenhado = self._lugar = self._opacidade = self._k = None
        self._visivel = False
        self._imagens = {}
        self._visto = {}
        self.update_idletasks()
        disp.ignorar_mouse(self.winfo_id())

    def mostrar(self, aparencia, dados):
        desenhado = aparencia.itens, aparencia.tema, aparencia.tamanho
        if desenhado != self._desenhado:
            self._desenhado = desenhado
            self._montar(aparencia)
        if aparencia.opacidade != self._opacidade:
            self._opacidade = aparencia.opacidade
            self.attributes("-alpha", aparencia.opacidade / 100)
        lugar = self._posicao(aparencia)
        if lugar != self._lugar:
            self._lugar = lugar
            self.geometry("+{}+{}".format(*lugar))
        for atualizar in self._partes:
            atualizar(dados)
        if not self._visivel:
            self._visivel = True
            self.deiconify()

    def esconder(self):
        if self._visivel:
            self._visivel = False
            self.withdraw()

    def _posicao(self, aparencia):
        sobra_x = self.winfo_screenwidth() - self._largura
        sobra_y = self.winfo_screenheight() - self._altura
        if aparencia.canto == "inf_livre":
            return round(sobra_x * aparencia.x / 100), round(sobra_y * aparencia.y / 100)
        vertical, horizontal = aparencia.canto.split("_")
        x = {"esq": self.MARGEM, "meio": sobra_x // 2, "dir": sobra_x - self.MARGEM}[horizontal]
        return x, self.MARGEM if vertical == "sup" else sobra_y - self.MARGEM

    # ------------------------------------------------------------ desenho

    def _montar(self, aparencia):
        """Desenha tudo de novo: só acontece quando muda o que aparece, o tema ou o tamanho."""
        k = aparencia.tamanho / 100
        if k != self._k:
            self._k = k
            self._imagens.clear()
        self._tela.delete("all")
        self._visto.clear()
        self._partes = []
        analogico = aparencia.tema == "analogico"
        luzes = [i for i in LUZES if i in aparencia.itens]
        blocos = [(i, ITENS[i][analogico]) for i in ITENS if i in aparencia.itens and i not in LUZES]
        if luzes:
            blocos.append(("luzes", 42))
        largura = max(self.ALTURA if len(blocos) == 1 and not luzes else 0, sum(b[1] for b in blocos))
        self._largura, self._altura = round(largura * k), round(self.ALTURA * k)
        self._tela.config(width=self._largura, height=self._altura)
        self._cartao(self._largura, self._altura)
        x = (largura - sum(b[1] for b in blocos)) / 2
        for nome, tamanho in blocos:
            meio = x + tamanho / 2
            if nome == "luzes":
                for n, luz in enumerate(luzes):
                    self._luz(luz, meio, 42 + 24 * (n - (len(luzes) - 1) / 2))
            elif nome in PEDAIS:
                (self._pedal_analogico if analogico else self._pedal_digital)(nome, meio)
            elif nome == "angulo":
                (self._angulo_analogico if analogico else self._angulo_digital)(meio)
            else:
                getattr(self, f"_{nome}")(meio, analogico)
            x += tamanho

    def _cartao(self, largura, altura):
        a, r = 2, 18 * self._k
        d, b = largura - 2, altura - 2
        self._tela.create_polygon(a + r, a, d - r, a, d, a, d, a + r, d, b - r, d, b, d - r, b, a + r, b,
                                  a, b, a, b - r, a, a + r, a, a, smooth=True, fill=FUNDO)

    def _imagem(self, chave, criar):
        """Calcular uma imagem custa caro, então cada uma é feita só uma vez por tamanho."""
        if chave not in self._imagens:
            self._imagens[chave] = criar()
        return self._imagens[chave]

    def _texto(self, x, y, tamanho, peso="bold", **opcoes):
        k = self._k
        return self._tela.create_text(x * k, y * k, font=(FONTE, -round(tamanho * k), peso), **opcoes)

    def _por(self, item, **opcoes):
        """Só mexe no que mudou, porque isto roda 30 vezes por segundo."""
        if self._visto.get(item) != opcoes:
            self._visto[item] = opcoes
            self._tela.itemconfig(item, **opcoes)

    def _mudou(self, chave, valor):
        antes, self._visto[chave] = self._visto.get(chave), valor
        return antes != valor

    def _marcha(self, meio, analogico):
        if analogico:
            self._mostrador(meio, 42, 35)
        letra = self._texto(meio, 41 if analogico else 42, 38 if analogico else 51)
        self._partes.append(lambda d: self._por(letra, text=d.marcha, fill=d.cor))

    def _volante(self, meio, _analogico):
        volante = VolanteDesenhado(self._tela, meio * self._k, 42 * self._k, 31 * self._k, FUNDO)
        self._partes.append(lambda d: volante.mostrar(d.graus, d.ativo))

    def _latencia(self, meio, _analogico):
        numero = self._texto(meio, 36, 18, fill=BRANCO)
        self._texto(meio, 55, 11, "normal", text="ms", fill=CINZA)
        contagem = [0]

        def atualizar(d):
            if contagem[0] % 10 == 0:  # três vezes por segundo já é o bastante para ler
                self._por(numero, text=f"{d.latencia:.2f}")
            contagem[0] += 1
        self._partes.append(atualizar)

    def _luz(self, nome, x, y):
        k, (simbolo, acesa) = self._k, LUZES[nome]
        apagada = misturar(acesa, FUNDO, 0.78)
        lado = 2 * math.ceil(10 * k)
        imagens = [self._imagem((nome, cor), lambda cor=cor: desenho(
            lado, lado, (tudo, FUNDO), (caixa(0, 0, lado, lado, lado / 2), cor), espelhar=True))
            for cor in (apagada, acesa)]
        fundo = self._tela.create_image(x * k, y * k, image=imagens[0])
        letra = self._texto(x, y, 12 if len(simbolo) == 1 else 9, text=simbolo)

        def atualizar(d):
            ligada = bool(getattr(d, nome))
            if self._mudou(fundo, ligada):
                self._tela.itemconfig(fundo, image=imagens[ligada])
                self._tela.itemconfig(letra, fill=FUNDO if ligada else misturar(acesa, FUNDO, 0.35))
        self._partes.append(atualizar)

    # tema digital: barras e números

    def _pedal_digital(self, nome, meio):
        k, topo, base = self._k, 11, 61
        e, d = (meio - 9) * k, (meio + 9) * k
        self._tela.create_rectangle(e, topo * k, d, base * k, fill=TRILHO, width=0)
        barra = self._tela.create_rectangle(e, base * k, d, base * k, fill=PEDAIS[nome], width=0)
        largura, altura = round(18 * k), round((base - topo) * k)
        moldura = self._imagem(("moldura",), lambda: desenho(
            12, 12, (fora(caixa(0, 0, 12, 12, 4)), FUNDO), espelhar=True, tamanho=(largura, altura)))
        self._tela.create_image(e, topo * k, image=moldura, anchor="nw")
        numero = self._texto(meio, 71, 11, fill=BRANCO)

        def atualizar(dados):
            valor = getattr(dados, nome)
            if self._mudou(nome, round(valor * 100)):
                self._tela.coords(barra, e, (base - valor * (base - topo)) * k, d, base * k)
                self._tela.itemconfig(barra, state="normal" if valor else "hidden")
                self._tela.itemconfig(numero, text=f"{valor:.0%}")
        self._partes.append(atualizar)

    def _angulo_digital(self, meio):
        k, metade = self._k, 32
        numero = self._texto(meio, 34, 22, fill=BRANCO)
        y0, y1 = 57 * k, 63 * k
        self._tela.create_rectangle((meio - metade) * k, y0, (meio + metade) * k, y1, fill=TRILHO, width=0)
        barra = self._tela.create_rectangle(0, 0, 0, 0, fill=AZUL, width=0)
        self._tela.create_line(meio * k, 54 * k, meio * k, 66 * k, fill=CINZA, width=max(1, round(k)))

        def atualizar(d):
            self._por(numero, text=em_graus(d.graus))
            if self._mudou("direcao", round(d.direcao * 100)):
                fim = meio + metade * d.direcao
                self._tela.coords(barra, min(meio, fim) * k, y0, max(meio, fim) * k, y1)
        self._partes.append(atualizar)

    # tema analógico: mostradores com ponteiro

    def _mostrador(self, x, y, raio):
        k = self._k
        lado = 2 * math.ceil((raio + 2) * k)
        aro = self._imagem(("aro", raio), lambda: desenho(
            lado, lado, (tudo, FUNDO), (anel(lado / 2, lado / 2, raio * k, 3 * k), TRILHO), espelhar=True))
        self._tela.create_image(x * k, y * k, image=aro)

    def _raio(self, x, y, de, ate, angulo):
        """Pontas de um traço que sai do centro. Ângulo 0 aponta para cima e cresce para a direita."""
        s, c = math.sin(math.radians(angulo)), -math.cos(math.radians(angulo))
        return [v * self._k for v in (x + de * s, y + de * c, x + ate * s, y + ate * c)]

    def _com_ponteiro(self, meio, cor, marcas, chave, angulo, texto):
        k = self._k
        self._mostrador(meio, 42, 35)
        for marca in marcas:
            self._tela.create_line(*self._raio(meio, 42, 27, 32, marca), fill=CINZA, width=max(1, 1.6 * k))
        ponteiro = self._tela.create_line(0, 0, 0, 0, fill=cor, width=max(2, 3 * k), capstyle="round")
        r = 4 * k
        self._tela.create_oval(meio * k - r, 42 * k - r, meio * k + r, 42 * k + r, fill=cor, width=0)
        numero = self._texto(meio, 63, 12, fill=BRANCO)

        def atualizar(d):
            valor = angulo(d)
            if self._mudou(chave, round(valor)):
                self._tela.coords(ponteiro, *self._raio(meio, 42, 0, 26, valor))
            self._por(numero, text=texto(d))
        self._partes.append(atualizar)

    def _pedal_analogico(self, nome, meio):
        self._com_ponteiro(meio, PEDAIS[nome], range(-135, 136, 45), nome,
                           lambda d: -135 + 270 * getattr(d, nome), lambda d: f"{getattr(d, nome):.0%}")

    def _angulo_analogico(self, meio):
        self._com_ponteiro(meio, BRANCO, range(0, 360, 45), "angulo", lambda d: d.graus,
                           lambda d: em_graus(d.graus))
