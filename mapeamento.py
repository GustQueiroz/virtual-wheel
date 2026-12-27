"""Converte a leitura do volante em um estado de controle de Xbox. Sem acesso a hardware."""
import math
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
CURVAS = ("direcao", "acelerador", "freio", "embreagem")
RETA = (20, 40, 60, 80, 100)  # saída, em %, com 20, 40, 60, 80 e 100% de entrada
MODELOS_CURVA = {"normal": RETA, "suave": (12, 27, 45, 69, 100), "sensivel": (30, 52, 70, 86, 100),
                 "muito": (45, 68, 84, 94, 100)}
# (mínimo, máximo) de cada ajuste de pedal. Embreagem fraca demais nunca contaria como pisada.
RESPOSTA = {"forca": (50, 300), "comeco": (0, 50), "minimo": (0, 50), "maximo": (50, 100)}
RESPOSTA_EMBREAGEM = {"forca": (100, 300), "comeco": (0, 50)}

CONFIG_PADRAO = {
    "centro": CENTRO,
    "graus_ghub": 900,        # giro configurado no programa do volante (G HUB, por exemplo)
    "graus_total": 360,       # giro, de batente a batente, que vira tudo no jogo
    "giro_pelo_app": False,   # o app muda o giro do próprio volante (só alguns Logitech)
    "zona_morta_jogo": 20,    # % do analógico que o jogo ignora no centro
    "curva": 1.0,             # 1 = linear; maior = mais suave perto do centro
    "curvas": {nome: {"ligada": False, "pontos": list(RETA)} for nome in CURVAS},
    "suavizacao": 0,          # ms; tira o tremor da direção em troca de um pequeno atraso
    "folga": 0,               # graus que o volante gira sem que o sensor perceba, ao inverter o lado
    "sens_esquerda": 100,     # % da direção para cada lado
    "sens_direita": 100,
    "centro_ajuste": 0,       # graus somados ao centro marcado
    "centro_neutro": 0,       # graus para cada lado do centro que ainda contam como reto
    "forca_geral": 100,       # % de todas as forças abaixo
    "mola": 0,                # % da força que puxa o volante para o centro
    "mola_firmeza": 0,        # % do quanto ela cresce a cada grau; 0 = conforme a força
    "mola_volta": 0,          # % da força da mola enquanto o volante volta; só vale se for maior que a mola
    "mola_volta_graus": 3,    # quantos graus ele tem que voltar para isso valer
    "peso": 0,                # % de resistência, que cresce com a velocidade do giro
    "atrito": 0,              # % de resistência, igual em qualquer velocidade
    "vibracao": 0,            # % da vibração do jogo que vai para o volante
    "forca_sempre": False,    # manter mola, peso e atrito com o modo volante desligado
    "pedais": {"acelerador": None, "freio": None, "embreagem": None},
    # O que muda entre pisar e o jogo receber, em %: multiplica, ignora o começo, piso e teto.
    "resposta": {
        "acelerador": {"forca": 100, "comeco": 0, "minimo": 0, "maximo": 100},
        "freio": {"forca": 100, "comeco": 0, "minimo": 0, "maximo": 100},
        "embreagem": {"forca": 100, "comeco": 0},
    },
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
    "tempo_troca": 0.0,       # segundos sem acelerar depois de cada troca
    "embreagem_progressiva": False,  # solta o motor aos poucos, e não de uma vez
    "borboletas": False,      # câmbio sequencial, no lugar da alavanca
    "borboletas_botoes": [4, 5],  # subir e descer; só deixam de ser RB e LB com a opção ligada
    "auto_ligar": False,      # pedal liga o modo volante; WASD ou analógico desliga
    "piloto": False,          # um botão segura o acelerador onde ele está
    "botao_piloto": None,
    "tecla_piloto": "",
    "teclado": False,         # botões do volante que apertam teclas: [botão, tecla]
    "teclas": [[None, ""] for _ in range(6)],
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
    "overlay": True,          # informações por cima do jogo
    "overlay_itens": ["marcha"],
    "overlay_tema": "digital",
    "overlay_canto": "inf_dir",
    "overlay_x": 50,          # posição livre, em % da tela
    "overlay_y": 90,
    "overlay_tamanho": 100,
    "overlay_opacidade": 75,
    "freio_de_mao": "RB",     # botão que é o freio de mão no jogo, para o indicador do overlay
    "avisar_versao": True,    # procurar versão nova no GitHub ao abrir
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


def interpolar(pontos, t):
    """Curva lisa que sai do zero e passa pelos pontos, sem nunca descer entre eles."""
    passo = 1 / len(pontos)
    y = [0, *(p / 100 for p in pontos)]
    i = min(int(t / passo), len(pontos) - 1)
    subida = [(b - a) / passo for a, b in zip(y, y[1:])]

    def inclinacao(k):
        if 0 < k < len(subida):  # a média harmônica é o que impede a curva de passar do ponto
            a, b = subida[k - 1], subida[k]
            return 2 * a * b / (a + b) if a > 0 and b > 0 else 0.0
        ponta, vizinha = (subida[0], subida[1]) if k == 0 else (subida[-1], subida[-2])
        return _limitar(1.5 * ponta - 0.5 * vizinha, 0, 3 * ponta)

    u = t / passo - i
    return ((1 + 2 * u) * (1 - u) ** 2 * y[i] + u * (1 - u) ** 2 * passo * inclinacao(i)
            + u * u * (3 - 2 * u) * y[i + 1] + u * u * (u - 1) * passo * inclinacao(i + 1))


def _com_curva(cfg, nome, t):
    curva = cfg["curvas"][nome]
    return interpolar(curva["pontos"], t) if curva["ligada"] else t


def giro(valor, cfg):
    """Posição do volante -> graus a partir do centro, positivos para a direita."""
    return (valor - cfg["centro"]) / 32767 * (cfg["graus_ghub"] / 2)


def desvio_do_centro(cfg):
    """Graus entre o meio do sensor e o centro que o usuário escolheu."""
    return (cfg["centro"] - CENTRO) / 32767 * (cfg["graus_ghub"] / 2) + cfg["centro_ajuste"]


def giro_necessario(cfg):
    """Giro, de batente a batente, com que o volante vira tudo para os dois lados."""
    neutro, desvio = cfg["centro_neutro"], desvio_do_centro(cfg)
    direita, esquerda = (neutro + (cfg["graus_total"] / 2 - neutro) * 100 / cfg[lado]
                         for lado in ("sens_direita", "sens_esquerda"))
    return round(2 * max(direita + desvio, esquerda - desvio))


def corrigir_giro(leitura, giro_real, cfg):
    """Passa a leitura para a escala de cfg["graus_ghub"], que é a de todas as contas."""
    if not leitura or not giro_real or giro_real == cfg["graus_ghub"]:
        return leitura
    x = CENTRO + (leitura.eixos["x"] - CENTRO) * giro_real / cfg["graus_ghub"]
    return leitura._replace(eixos={**leitura.eixos, "x": x})


def direcao(valor, cfg):
    """Posição do volante -> -1..1 no analógico, já compensando a zona morta do jogo."""
    graus = giro(valor, cfg) - cfg["centro_ajuste"]
    lado = "sens_direita" if graus > 0 else "sens_esquerda"
    neutro = cfg["centro_neutro"]
    a = min(1.0, max(0.0, abs(graus) - neutro) / (cfg["graus_total"] / 2 - neutro) * (cfg[lado] / 100))
    zona = cfg["zona_morta_jogo"] / 100
    forma = _com_curva(cfg, "direcao", a) if cfg["curvas"]["direcao"]["ligada"] else a ** cfg["curva"]
    # A compensação entra aos poucos nos primeiros 2% do giro para não dar tranco no centro.
    saida = min(1.0, a / 0.02) * zona + (1 - zona) * forma
    return saida if graus > 0 else -saida


class Direcao:
    """O que depende do tempo na direção: a folga das engrenagens e a suavização."""

    def __init__(self):
        self.reiniciar()

    def reiniciar(self):
        self._entrada = self._saida = None
        self._desvio = self._quando = 0.0

    def atualizar(self, valor, cfg, agora):
        """Posição corrigida do volante, na mesma unidade da original."""
        if self._entrada is None:
            self._entrada = self._saida = valor
        # Ao inverter o lado, o aro gira a folga inteira antes de o sensor perceber. O desvio
        # devolve esses graus durante o começo do movimento, sem dar salto.
        meia = cfg["folga"] / 2 / (cfg["graus_ghub"] / 2) * 32767
        self._desvio = _limitar(self._desvio + valor - self._entrada, -meia, meia)
        alvo, tempo = valor + self._desvio, cfg["suavizacao"] / 1000
        if tempo and abs(alvo - self._saida) >= 1:
            self._saida += (alvo - self._saida) * (1 - math.exp((self._quando - agora) / tempo))
        else:
            self._saida = alvo
        self._entrada, self._quando = valor, agora
        return self._saida


def pedal(valor, cal):
    """Posição do pedal -> 0..1, com 3% de folga em cada ponta."""
    if not cal or cal["fundo"] == cal["solto"]:
        return 0.0
    t = (valor - cal["solto"]) / (cal["fundo"] - cal["solto"])
    return _limitar((t - 0.03) / 0.94, 0.0, 1.0)


def pressao(leitura, nome, cfg):
    cal = cfg["pedais"].get(nome)
    return pedal(leitura.eixos[cal["eixo"]], cal) if cal else 0.0


def resposta(pisado, nome, cfg):
    """O quanto o pedal vale quando está pisado, os dois de 0 a 1."""
    r = cfg["resposta"][nome]
    comeco = r["comeco"] / 100
    t = max(0.0, pisado - comeco) / (1 - comeco)
    valor = min(1.0, _com_curva(cfg, nome, t) * (r["forca"] / 100))
    minimo, maximo = r.get("minimo", 0) / 100, r.get("maximo", 100) / 100
    # O piso entra aos poucos nos primeiros 2% do curso, para não dar tranco.
    return min(1.0, t / 0.02) * minimo + (maximo - minimo) * valor


def efeito(leitura, nome, cfg):
    return resposta(pressao(leitura, nome, cfg), nome, cfg)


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
    return efeito(leitura, "embreagem", cfg) > 0.5


def usa_progressiva(cfg):
    return bool(cfg["cambio_manual"] and cfg["embreagem_progressiva"] and cfg["pedais"]["embreagem"])


def transmissao(leitura, cfg):
    """Quanto da força do motor passa pela embreagem, de 0 a 1."""
    if usa_progressiva(cfg):
        return _limitar((0.75 - efeito(leitura, "embreagem", cfg)) / 0.5, 0.0, 1.0)
    return 0.0 if usa_embreagem(cfg) and embreagem_pisada(leitura, cfg) else 1.0


def usa_borboletas(cfg):
    return cfg["cambio_manual"] and cfg["borboletas"]


def _so_do_cambio(cfg):
    """Botões que, enquanto trocam de marcha, não apertam mais nada."""
    return cfg["borboletas_botoes"] if usa_borboletas(cfg) else ()


class Cambio:
    """Decide qual marcha vale a partir da alavanca (ou das borboletas) e da embreagem.

    Na alavanca, do ponto morto só entram a 1ª e a ré; de uma marcha dá para ir a qualquer outra.
    Como toda troca cruza o neutro, ele só conta como ponto morto se a alavanca ficar parada ali
    por mais de cfg["tempo_neutro"] segundos.
    """
    SAEM_DO_NEUTRO = ("1", "R")

    def __init__(self):
        self.recusou_em = -math.inf  # quando foi a última troca recusada
        self.reiniciar()

    def reiniciar(self):
        """Na próxima leitura, vale a posição em que a alavanca já estiver."""
        self.marcha = None      # marcha que está valendo
        self.recusada = None    # marcha em que a alavanca está, mas que não entrou
        self.trocando = False   # True no tempo de troca, em que o carro não acelera
        self._trocou_em = -math.inf
        self._de_passagem = None  # quando saiu da última marcha; None = ponto morto de verdade
        self._modo = None       # tipo de câmbio e marchas em uso na última leitura
        self._apertados = 0     # botões da última leitura, para as borboletas

    @property
    def neutro(self):
        """Ponto morto de verdade, e não a passagem de uma marcha para outra."""
        return self.marcha is None and self._de_passagem is None

    def esperar(self, leitura):
        """Mantém a marcha, sem deixar borboleta apertada agora valer depois."""
        self._apertados = leitura.botoes

    def atualizar(self, leitura, cfg, agora):
        modo = cfg["borboletas"], marchas(cfg)
        if self._modo != modo:  # primeira leitura, ou mudou o tipo de câmbio ou a quantidade
            self.reiniciar()
            self._modo = modo
            self.esperar(leitura)
            if not cfg["borboletas"]:
                self.marcha = posicao_alavanca(leitura, cfg)
            return
        marcha, recusada = self.marcha, self.recusada
        if cfg["borboletas"]:
            self._borboletas(leitura, cfg, agora)
        else:
            self._alavanca(leitura, cfg, agora)
        if self.recusada and self.recusada != recusada:
            self.recusou_em = agora
        if self.marcha and self.marcha != marcha:
            self._trocou_em = agora
        self.trocando = agora - self._trocou_em < cfg["tempo_troca"]

    def _borboletas(self, leitura, cfg, agora):
        """Uma marcha por toque: ré, ponto morto, 1ª, 2ª..."""
        novos = leitura.botoes & ~self._apertados
        self.esperar(leitura)
        subiu, desceu = (i is not None and novos >> i & 1 for i in cfg["borboletas_botoes"])
        if subiu == desceu:
            return
        ordem = ("R", None, *marchas(cfg)[:-1])
        nova = ordem.index(self.marcha) + (1 if subiu else -1)
        if 0 <= nova < len(ordem) and (not usa_embreagem(cfg) or embreagem_pisada(leitura, cfg)):
            self.marcha = ordem[nova]
        else:
            self.recusou_em = agora

    def _alavanca(self, leitura, cfg, agora):
        alavanca = posicao_alavanca(leitura, cfg)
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
        elif alavanca in self.SAEM_DO_NEUTRO or not self.neutro:
            self.marcha, self._de_passagem = alavanca, None
        else:
            self.recusada = alavanca


def pedais(leitura, cfg, marcha, recusada=None, trocando=False, piloto=None):
    """(acelerador, freio) de 0 a 1, já com o piloto automático e o câmbio manual aplicados."""
    acelerador, freio = efeito(leitura, "acelerador", cfg), efeito(leitura, "freio", cfg)
    acelerador = max(acelerador, piloto or 0.0)
    if cfg["cambio_manual"]:
        if recusada:
            return 0.0, 0.0
        # O curso inteiro do pedal vira 0 até o limite da marcha.
        acelerador *= 0 if marcha is None or trocando \
            else limite(cfg, marcha) / 100 * transmissao(leitura, cfg)
        if marcha == "R":
            acelerador, freio = freio, acelerador
    return acelerador, freio


def teclas(leitura, cfg):
    """Teclas do teclado que os botões do volante estão apertando agora."""
    if not cfg["teclado"]:
        return set()
    return {tecla for indice, tecla in cfg["teclas"] if tecla and indice is not None
            and leitura.botoes >> indice & 1 and indice not in _so_do_cambio(cfg)}


def montar(leitura, cfg, marcha=None, recusada=None, trocando=False, piloto=None, x=None):
    """x: posição do volante já tratada pela Direcao; sem ela, vale a da leitura."""
    botoes = direcional(leitura.pov)
    for nome, indice in cfg["botoes"].items():
        if indice is not None and leitura.botoes >> indice & 1 and indice not in _so_do_cambio(cfg):
            botoes |= BOTOES_XBOX[nome]
    if cfg["embreagem_vira"] and not usa_embreagem(cfg) and not usa_progressiva(cfg) \
            and embreagem_pisada(leitura, cfg):
        botoes |= BOTOES_XBOX[cfg["embreagem_vira"]]
    acelerador, freio = pedais(leitura, cfg, marcha, recusada, trocando, piloto)
    return Pad(
        botoes=botoes,
        lt=round(freio * 255),
        rt=round(acelerador * 255),
        lx=round(direcao(leitura.eixos[EIXO_DIRECAO] if x is None else x, cfg) * 32767),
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
