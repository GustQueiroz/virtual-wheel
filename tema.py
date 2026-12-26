"""Cores e aparência dos controles da tela. As imagens são desenhadas aqui, sem arquivos nem pacotes."""
import base64
import math
import struct
import tkinter as tk
import zlib
from tkinter import ttk

FUNDO, CARTAO = "#0f1726", "#182338"
CAMPO, CAMPO_ATIVO, BORDA = "#24324d", "#304265", "#3a4d73"
TEXTO, CINZA = "#e8eefb", "#97a6c3"
VERDE, VERMELHO, AZUL, LARANJA = "#4bd18a", "#ff8276", "#6ea8ff", "#ff7a1a"
AZUL_FORTE, VERDE_FORTE = "#2f6df0", "#1f9d5b"
FONTE = "Segoe UI"


# ---------------------------------------------------------------- imagens

def rgb(cor):
    return tuple(int(cor[i:i + 2], 16) for i in (1, 3, 5))


def misturar(a, b, parte):
    """Cor entre a e b; parte = quanto de b."""
    return "#" + "".join(f"{round(x + (y - x) * parte):02x}" for x, y in zip(rgb(a), rgb(b)))


def _cobertura(distancia):
    """Quanto do pixel está dentro da forma: é o que deixa a borda lisa em vez de serrilhada."""
    return min(1.0, max(0.0, 0.5 - distancia))


def _png(linhas, largura):
    def bloco(tipo, dados):
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))
    cabecalho = struct.pack(">IIBBBBB", largura, len(linhas), 8, 6, 0, 0, 0)
    pontos = zlib.compress(b"".join(b"\0" + linha for linha in linhas))
    dados = b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", cabecalho) + bloco(b"IDAT", pontos) + bloco(b"IEND", b"")
    return tk.PhotoImage(data=base64.b64encode(dados))


def desenho(largura, altura, *formas, tamanho=None, espelhar=False):
    """Imagem com as formas empilhadas: pares (distância até a borda em x, y; cor).

    tamanho: estica o meio até essa largura e altura, sem deformar os cantos.
    espelhar: calcula só um quarto e repete nos outros, para figuras iguais dos quatro lados.
    """
    formas, linhas = [(distancia, rgb(cor)) for distancia, cor in formas], []
    for y in range(altura // 2 if espelhar else altura):
        linha = []
        for x in range(largura // 2 if espelhar else largura):
            cor, alfa = (0, 0, 0), 0.0
            for distancia, nova in formas:
                c = _cobertura(distancia(x + 0.5, y + 0.5))
                if c == 1:
                    cor, alfa = nova, 1.0
                elif c:
                    total = c + alfa * (1 - c)
                    cor = [(n * c + v * alfa * (1 - c)) / total for n, v in zip(nova, cor)]
                    alfa = total
            linha.append(bytes((round(cor[0]), round(cor[1]), round(cor[2]), round(alfa * 255))))
        linhas.append(linha + linha[::-1] if espelhar else linha)
    if espelhar:
        linhas += linhas[::-1]
    if tamanho:
        x, y = largura // 2, altura // 2
        linhas = [linha[:x] + linha[x:x + 1] * (tamanho[0] - largura) + linha[x:] for linha in linhas]
        linhas = linhas[:y] + linhas[y:y + 1] * (tamanho[1] - altura) + linhas[y:]
    return _png([b"".join(linha) for linha in linhas], len(linhas[0]))


def tudo(_x, _y):
    """Forma que cobre a imagem inteira: o fundo. Sem transparência o Tk pinta bem mais rápido."""
    return -1


def caixa(x0, y0, x1, y1, raio):
    """Distância até a borda de um retângulo de cantos redondos (negativa dentro dele)."""
    cx, cy, mx, my = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - raio, (y1 - y0) / 2 - raio

    def distancia(x, y):
        dx, dy = abs(x - cx) - mx, abs(y - cy) - my
        return math.hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - raio
    return distancia


def circulo(cx, cy, raio):
    return lambda x, y: math.hypot(x - cx, y - cy) - raio


def anel(cx, cy, raio, largura):
    return lambda x, y: abs(math.hypot(x - cx, y - cy) - raio) - largura / 2


def fora(forma):
    return lambda x, y: -forma(x, y)


def logo(ico, lado):
    """A versão de `lado` pixels que está dentro do .ico, ou None se não der para ler."""
    try:
        dados = ico.read_bytes()
        for i in range(struct.unpack_from("<H", dados, 4)[0]):
            largura, *_, tamanho, inicio = struct.unpack_from("<BBBBHHII", dados, 6 + 16 * i)
            if largura == lado:
                return tk.PhotoImage(data=base64.b64encode(dados[inicio:inicio + tamanho]))
    except (OSError, struct.error, tk.TclError):
        pass
    return None


# ---------------------------------------------------------------- controles

def aplicar(janela):
    """Muda a aparência de todos os controles. Só precisa ser chamada uma vez por janela."""
    janela.configure(bg=FUNDO)
    # Vale para os controles sem ttk.
    janela.tk_setPalette(background=FUNDO, foreground=TEXTO, activeBackground=CAMPO_ATIVO,
                         activeForeground=TEXTO, highlightBackground=FUNDO, highlightColor=AZUL,
                         insertBackground=TEXTO, selectBackground=AZUL_FORTE, selectForeground="#ffffff",
                         disabledForeground=CINZA, troughColor=CAMPO)
    for opcao, valor in (("background", CAMPO), ("foreground", TEXTO), ("font", (FONTE, 9)),
                         ("selectBackground", AZUL_FORTE), ("selectForeground", "#ffffff"),
                         ("borderWidth", 0), ("highlightThickness", 0), ("relief", "flat")):
        janela.option_add(f"*TCombobox*Listbox.{opcao}", valor)
    for controle in ("Entry", "Button"):  # os da janelinha que pergunta o nome do preset
        for opcao, valor in (("background", CAMPO), ("relief", "flat"), ("borderWidth", 4)):
            janela.option_add(f"*{controle}.{opcao}", valor)

    estilo = ttk.Style(janela)
    estilo.theme_create("virtual_wheel", parent="default")
    estilo.theme_use("virtual_wheel")
    estilo.configure(".", background=FUNDO, foreground=TEXTO, font=(FONTE, 9), borderwidth=0,
                     focuscolor=AZUL)
    guardadas = janela.imagens_do_tema = []  # o Tk apaga a imagem que ninguém mais segura

    esticavel = {"border": 8, "padding": 0, "width": 20, "height": 20, "sticky": "nsew"}

    def elemento(nome, padrao, *por_estado, **opcoes):
        guardadas.extend([padrao, *(e[-1] for e in por_estado)])
        estilo.element_create(nome, "image", padrao, *por_estado, **opcoes)

    def placa(cor, borda=None, raio=7):
        # Bem maior que os cantos: o Tk repete o miolo até encher o controle, e repetir pouco é rápido
        formas = [(tudo, FUNDO), (caixa(0, 0, 20, 20, raio), borda or cor)]
        if borda:
            formas.append((caixa(1.5, 1.5, 18.5, 18.5, raio - 1.5), cor))
        return desenho(20, 20, *formas, tamanho=(216, 60), espelhar=True)

    def botao(nome, cor, ativo, texto=TEXTO, **opcoes):
        fundo = f"{nome}.fundo"
        elemento(fundo, placa(cor), ("pressed", placa(misturar(cor, FUNDO, 0.3))), ("active", placa(ativo)),
                 ("focus", placa(cor, AZUL)), **esticavel)
        estilo.layout(nome, [(fundo, {"sticky": "nsew", "children": [
            ("Button.padding", {"sticky": "nsew", "children": [("Button.label", {"sticky": "nsew"})]})]})])
        estilo.configure(nome, **{"padding": (11, 5), "anchor": "center", "foreground": texto, **opcoes})

    botao("TButton", CAMPO, CAMPO_ATIVO)
    grande = {"font": (FONTE, 14, "bold"), "padding": (10, 12)}
    botao("Ligado.TButton", VERDE_FORTE, misturar(VERDE_FORTE, "#ffffff", 0.12), "#ffffff", **grande)
    botao("Desligado.TButton", CAMPO, CAMPO_ATIVO, **grande)
    botao("Aprendendo.TButton", AZUL_FORTE, AZUL_FORTE, "#ffffff")

    def chave(cor, bola, x):
        # 8 pixels vazios à direita separam a chave do texto
        return desenho(44, 20, (tudo, FUNDO), (caixa(0, 0, 36, 20, 10), cor), (circulo(x, 10, 7), bola))

    elemento("Chave.indicador", chave(CAMPO, CINZA, 10), ("selected", chave(AZUL_FORTE, "#ffffff", 26)),
             ("active", chave(CAMPO_ATIVO, CINZA, 10)), sticky="w")
    estilo.layout("TCheckbutton", [("Checkbutton.padding", {"sticky": "nswe", "children": [
        ("Chave.indicador", {"side": "left", "sticky": ""}),
        ("Checkbutton.focus", {"side": "left", "sticky": "w", "children": [
            ("Checkbutton.label", {"sticky": "nswe"})]})]})])
    estilo.configure("TCheckbutton", padding=(0, 3), focusthickness=1)
    estilo.map("TCheckbutton", background=[("active", FUNDO)])

    # O Tk acha estas duas peças pelo fim do nome: trough é o trilho e slider é o pino.
    trilho = desenho(20, 20, (tudo, FUNDO), (caixa(0, 7, 20, 13, 3), CAMPO), tamanho=(216, 20))
    elemento("Regua.trough", trilho, border=(8, 0), padding=0, width=20, sticky="ew")
    elemento("Regua.slider", desenho(18, 20, (circulo(9, 10, 8), AZUL)),
             ("active", desenho(18, 20, (circulo(9, 10, 8.8), misturar(AZUL, "#ffffff", 0.35)))), sticky="")
    estilo.layout("Horizontal.TScale", [("Regua.trough", {"sticky": "ew", "children": [
        ("Regua.slider", {"side": "left", "sticky": ""})]})])

    def seta(cor):
        def distancia(x, y):  # um "v" de traço arredondado
            dx = abs(x - 8)
            t = min(1, max(0, ((4 - dx) + (y - 8)) / 8))
            return math.hypot(dx - 4 * (1 - t), y - 8 - 4 * t) - 0.9
        return desenho(20, 20, (distancia, cor))

    elemento("Lista.fundo", placa(CAMPO), ("active", placa(CAMPO_ATIVO)), ("focus", placa(CAMPO, AZUL)),
             **esticavel)
    elemento("Lista.seta", seta(CINZA), sticky="")
    estilo.layout("TCombobox", [("Lista.fundo", {"sticky": "nsew", "children": [
        ("Lista.seta", {"side": "right", "sticky": ""}),
        ("Combobox.padding", {"expand": "1", "sticky": "nswe", "children": [
            ("Combobox.textarea", {"sticky": "nswe"})]})]})])
    estilo.configure("TCombobox", padding=(10, 5, 2, 5), foreground=TEXTO, selectbackground=CAMPO,
                     selectforeground=TEXTO, insertcolor=TEXTO)
    estilo.map("TCombobox", selectbackground=[("active", CAMPO_ATIVO)])
    # Barra de rolagem fina e sem setas, também nas listas. O Tk acha o pino pelo nome: thumb
    pino = {"border": (0, 6), "padding": 0, "width": 10, "height": 30, "sticky": "nsew"}

    def capsula(cor, fundo=FUNDO):
        return desenho(10, 14, (tudo, fundo), (caixa(2, 0, 8, 14, 3), cor), tamanho=(10, 60), espelhar=True)
    elemento("Barra.trough", desenho(10, 14, (tudo, FUNDO), tamanho=(10, 60)), width=10, sticky="ns")
    elemento("Barra.thumb", capsula(BORDA), ("disabled", capsula(FUNDO)), ("active", capsula(CINZA)), **pino)
    estilo.layout("Vertical.TScrollbar", [("Barra.trough", {"sticky": "ns", "children": [
        ("Barra.thumb", {"expand": "1", "sticky": "nswe"})]})])

    elemento("Aba.fundo", placa(FUNDO), ("selected", placa(CAMPO)), ("active", placa(CARTAO)), **esticavel)
    estilo.layout("TNotebook.Tab", [("Aba.fundo", {"sticky": "nsew", "children": [
        ("Notebook.padding", {"sticky": "nsew", "children": [("Notebook.label", {"sticky": ""})]})]})])
    estilo.configure("TNotebook", tabmargins=(0, 0, 0, 4))
    estilo.configure("TNotebook.Tab", padding=(12, 7), font=(FONTE, 10), foreground=CINZA)
    estilo.map("TNotebook.Tab", foreground=[("selected", "#ffffff"), ("active", TEXTO)])
