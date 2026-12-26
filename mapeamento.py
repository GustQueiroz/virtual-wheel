"""Converte a leitura do volante em um estado de controle de Xbox. Sem acesso a hardware."""
from typing import NamedTuple

EIXOS = ("x", "y", "z", "r", "u", "v")
EIXO_DIRECAO = "x"
CENTRO = 32767
POV_SOLTO = 65535

BOTOES_XBOX = {
    "A": 0x1000, "B": 0x2000, "X": 0x4000, "Y": 0x8000,
    "LB": 0x0100, "RB": 0x0200, "LS": 0x0040, "RS": 0x0080,
    "Start": 0x0010, "Back": 0x0020, "Guide": 0x0400,
    "Cima": 0x0001, "Baixo": 0x0002, "Esquerda": 0x0004, "Direita": 0x0008,
}

MIN_MARCHAS, MAX_MARCHAS = 2, 7  # contando a ré, que é sempre a última

CONFIG_PADRAO = {
    "centro": CENTRO,
    "graus_ghub": 900,        # giro configurado no programa do volante (G HUB, por exemplo)
    "graus_total": 360,       # giro, de batente a batente, que vira tudo no jogo
    "zona_morta_jogo": 20,    # % do analógico que o jogo ignora no centro
    "curva": 1.0,             # 1 = linear; maior = mais suave perto do centro
    "pedais": {"acelerador": None, "freio": None, "embreagem": None},
    "embreagem_vira": "",     # botão de Xbox apertado pela embreagem
    # Numeração usual do G920; a tela do app permite reaprender cada um.
    "botoes": {"A": 0, "B": 1, "X": 2, "Y": 3, "RB": 4, "LB": 5,
               "Start": 6, "Back": 7, "RS": 8, "LS": 9},
    "botao_alternar": 10,
    "tecla_alternar": "F7",
    "cambio_manual": False,
    "cambio_embreagem": False,  # exige pisar na embreagem para trocar de marcha
    "tempo_neutro": 1.0,      # segundos parado no neutro para virar ponto morto
    "botao_cambio": None,
    "tecla_cambio": "F6",
    "num_marchas": 4,
    # Botão de cada posição da alavanca: da 1ª à 6ª e, por último, a posição R original.
    "posicoes": [12, 13, 14, 15, 16, 17, 11],
    # % do acelerador em cada marcha, para cada quantidade de marchas; o último valor é a ré.
    "limites_marcha": {
        "2": [100, 100],
        "3": [40, 100, 100],
        "4": [20, 40, 100, 100],
        "5": [20, 40, 70, 100, 100],
        "6": [20, 35, 50, 75, 100, 100],
        "7": [15, 30, 45, 60, 80, 100, 100],
    },
    "juntar_controle": True,
    "preset_ativo": "",
    "overlay": True,          # marcha atual por cima do jogo
    "overlay_canto": "inf_dir",
    "volante": "",            # "VVVV:PPPP" escolhido na tela; vazio = reconhecer sozinho
    "aparelho": "",           # volante a que se referem os ajustes acima
    "aparelhos": {},          # ajustes dos outros volantes já usados
    "idioma": "",             # vazio = usar o idioma do Windows
}


class Leitura(NamedTuple):
    eixos: dict
    botoes: int = 0
    pov: int = POV_SOLTO


class Pad(NamedTuple):
    botoes: int = 0
    lt: int = 0
    rt: int = 0
    lx: int = 0
    ly: int = 0
    rx: int = 0
    ry: int = 0


NEUTRO = Pad()


def _limitar(v, minimo, maximo):
    return max(minimo, min(maximo, v))


def direcao(valor, cfg):
    """Posição do volante -> -1..1 no analógico, já compensando a zona morta do jogo."""
    graus = (valor - cfg["centro"]) / 32767 * (cfg["graus_ghub"] / 2)
    s = _limitar(graus / (cfg["graus_total"] / 2), -1.0, 1.0)
    a = abs(s)
    zona = cfg["zona_morta_jogo"] / 100
    # A compensação entra aos poucos nos primeiros 2% do giro para não dar tranco no centro.
    saida = min(1.0, a / 0.02) * zona + (1 - zona) * a ** cfg["curva"]
    return saida if s >= 0 else -saida


def pedal(valor, cal):
    """Posição do pedal -> 0..1, com 3% de folga em cada ponta."""
    if not cal or cal["fundo"] == cal["solto"]:
        return 0.0
    t = (valor - cal["solto"]) / (cal["fundo"] - cal["solto"])
    return _limitar((t - 0.03) / 0.94, 0.0, 1.0)


def pressao(leitura, nome, cfg):
    cal = cfg["pedais"].get(nome)
    return pedal(leitura.eixos[cal["eixo"]], cal) if cal else 0.0


def direcional(pov):
    if pov > 35999:
        return 0
    b = 0
    if pov >= 29250 or pov <= 6750:
        b |= BOTOES_XBOX["Cima"]
    if 2250 <= pov <= 15750:
        b |= BOTOES_XBOX["Direita"]
    if 11250 <= pov <= 24750:
        b |= BOTOES_XBOX["Baixo"]
    if 20250 <= pov <= 33750:
        b |= BOTOES_XBOX["Esquerda"]
    return b


def marchas(cfg):
    """Nomes das marchas em uso, na ordem das posições. Com 4: ("1", "2", "3", "R")."""
    return (*map(str, range(1, cfg["num_marchas"])), "R")


def limites(cfg):
    """Lista dos limites da quantidade de marchas em uso, na ordem de marchas()."""
    return cfg["limites_marcha"][str(cfg["num_marchas"])]


def limite(cfg, marcha):
    return dict(zip(marchas(cfg), limites(cfg))).get(marcha, 0)


def posicao_alavanca(leitura, cfg):
    """Marcha em que a alavanca está, ou None no ponto morto ou em posição sem uso."""
    for marcha, indice in zip(marchas(cfg), cfg["posicoes"]):
        if indice is not None and leitura.botoes >> indice & 1:
            return marcha
    return None


def usa_embreagem(cfg):
    # Sem o pedal calibrado seria impossível trocar de marcha, então a opção não vale.
    return bool(cfg["cambio_manual"] and cfg["cambio_embreagem"] and cfg["pedais"]["embreagem"])


def embreagem_pisada(leitura, cfg):
    return pressao(leitura, "embreagem", cfg) > 0.5


class Cambio:
    """Decide qual marcha vale a partir da alavanca, da embreagem e do ponto morto.

    Do ponto morto só entram a 1ª e a ré; de uma marcha dá para ir a qualquer outra. Como toda
    troca cruza o neutro, ele só conta como ponto morto se a alavanca ficar parada ali por mais
    de cfg["tempo_neutro"] segundos.
    """
    SAEM_DO_NEUTRO = ("1", "R")

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        """Na próxima leitura, vale a posição em que a alavanca já estiver."""
        self.marcha = None      # marcha que está valendo
        self.recusada = None    # marcha em que a alavanca está, mas que não entrou
        self._de_passagem = None  # quando saiu da última marcha; None = ponto morto de verdade
        self._marchas = None    # marchas em uso na última leitura

    def atualizar(self, leitura, cfg, agora):
        alavanca = posicao_alavanca(leitura, cfg)
        if self._marchas != marchas(cfg):  # primeira leitura, ou mudou a quantidade de marchas
            self.reiniciar()
            self.marcha, self._marchas = alavanca, marchas(cfg)
            return
        if self.marcha is None and self._de_passagem is not None:
            if alavanca is not None:
                # Já chegou na outra marcha: esperar a embreagem não gasta o tempo da passagem.
                self._de_passagem = agora
            elif agora - self._de_passagem > cfg["tempo_neutro"]:
                self._de_passagem = None
        if alavanca != self.recusada:
            self.recusada = None
        if usa_embreagem(cfg) and not embreagem_pisada(leitura, cfg):
            return  # sem pisar, a alavanca não tem efeito
        if alavanca is None:
            if self.marcha is not None:
                self.marcha, self._de_passagem = None, agora
        elif alavanca in self.SAEM_DO_NEUTRO or self.marcha is not None \
                or self._de_passagem is not None:
            self.marcha, self._de_passagem = alavanca, None
        else:
            self.recusada = alavanca


def pedais(leitura, cfg, marcha, recusada=None):
    """(acelerador, freio) de 0 a 1, já com o câmbio manual aplicado."""
    acelerador, freio = pressao(leitura, "acelerador", cfg), pressao(leitura, "freio", cfg)
    if cfg["cambio_manual"]:
        if recusada:
            return 0.0, 0.0
        solto = marcha is None or usa_embreagem(cfg) and embreagem_pisada(leitura, cfg)
        # O curso inteiro do pedal vira 0 até o limite da marcha.
        acelerador *= 0 if solto else limite(cfg, marcha) / 100
        if marcha == "R":
            acelerador, freio = freio, acelerador
    return acelerador, freio


def montar(leitura, cfg, marcha=None, recusada=None):
    botoes = direcional(leitura.pov)
    for nome, indice in cfg["botoes"].items():
        if indice is not None and leitura.botoes >> indice & 1:
            botoes |= BOTOES_XBOX[nome]
    if cfg["embreagem_vira"] and not usa_embreagem(cfg) and embreagem_pisada(leitura, cfg):
        botoes |= BOTOES_XBOX[cfg["embreagem_vira"]]
    acelerador, freio = pedais(leitura, cfg, marcha, recusada)
    return Pad(
        botoes=botoes,
        lt=round(freio * 255),
        rt=round(acelerador * 255),
        lx=round(direcao(leitura.eixos[EIXO_DIRECAO], cfg) * 32767),
    )


def juntar(volante, controle):
    """Une volante e controle físico: botões somam, e em cada eixo vale o mais acionado."""
    maior = lambda a, b: a if abs(a) >= abs(b) else b
    return Pad(volante.botoes | controle.botoes,
               max(volante.lt, controle.lt), max(volante.rt, controle.rt),
               maior(volante.lx, controle.lx), maior(volante.ly, controle.ly),
               maior(volante.rx, controle.rx), maior(volante.ry, controle.ry))


def calibrar_pedal(amostras):
    """Descobre eixo e curso de um pedal que foi até o fundo e voltou.

    A última amostra é o pedal solto. A primeira pode ser um valor falso (o G920 só
    manda dados quando algo se mexe), por isso ela não serve de referência.
    """
    if not amostras:
        return None
    melhor, curso = None, 0
    for eixo in EIXOS:
        if eixo == EIXO_DIRECAO:
            continue
        valores = [a[eixo] for a in amostras]
        solto = valores[-1]
        fundo = max((min(valores), max(valores)), key=lambda v: abs(v - solto))
        if abs(fundo - solto) > curso:
            melhor, curso = {"eixo": eixo, "solto": solto, "fundo": fundo}, abs(fundo - solto)
    return melhor if curso > 16000 else None
