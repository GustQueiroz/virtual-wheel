"""Volantes conhecidos e os presets de fábrica, todos feitos em cima do mesmo ajuste realista."""
import copy
from typing import NamedTuple

from mapeamento import CONFIG_PADRAO

ESTRELA = "★ "  # marca os presets de fábrica na lista
G920 = "046D:C262"

# O que muda de um volante para outro. Entra no preset, mas só vale no volante em que foi feito.
DO_VOLANTE = ("botoes", "botao_alternar", "botao_cambio", "botao_piloto", "teclas", "graus_ghub")
# O que o app guarda de cada volante, para trocar de um para outro sem perder nada.
LEMBRAR = ("centro", "centro_ajuste", "folga", "giro_pelo_app", "pedais", "posicoes", "borboletas_botoes",
           *DO_VOLANTE)

# Ajuste de base dos presets de fábrica: o resto é igual a CONFIG_PADRAO.
REALISTA = {
    "graus_total": 600, "zona_morta_jogo": 0, "curva": 1.5, "tecla_alternar": "F8",
    "num_marchas": 6,
    "limites_marcha": {**CONFIG_PADRAO["limites_marcha"], "6": [25, 40, 55, 75, 100, 100]},
}


class Modelo(NamedTuple):
    nome: str
    ids: tuple                 # "VVVV:PPPP", números USB do fabricante e do produto
    graus: int = 900           # giro máximo, de batente a batente
    botoes: dict = {}          # número do botão, a partir de 0; o que falta o usuário ensina
    alternar: int = None
    posicoes: tuple = (None,) * 7  # 1ª a 6ª e a ré original, na ordem de CONFIG_PADRAO["posicoes"]
    embreagem: bool = True
    cambio: str = ""           # "junto", "opcional" ou "" quando não se sabe o número das marchas


# Volantes de Xbox e de PlayStation da Logitech têm numeração diferente, inclusive na ré.
_XBOX = {"botoes": CONFIG_PADRAO["botoes"], "alternar": 10, "posicoes": (12, 13, 14, 15, 16, 17, 11),
         "cambio": "opcional"}
_PLAYSTATION = {"botoes": {"A": 0, "X": 1, "B": 2, "Y": 3, "RB": 4, "LB": 5, "Back": 8, "Start": 9,
                           "RS": 10, "LS": 11},
                "alternar": 24, "posicoes": (12, 13, 14, 15, 16, 17, 18), "cambio": "opcional"}
# O G27 usa o mesmo câmbio do G25, que é o que a Logitech documenta.
_G25 = {"botoes": {"RB": 4, "LB": 5}, "posicoes": (8, 9, 10, 11, 12, 13, 14), "cambio": "junto"}

MODELOS = (
    Modelo("Logitech G25", ("046D:C299",), **_G25),
    Modelo("Logitech G27", ("046D:C29B",), **_G25),
    Modelo("Logitech G29", ("046D:C24F", "046D:C260"), **_PLAYSTATION),
    Modelo("Logitech G920", (G920,), **_XBOX),
    Modelo("Logitech G923 (PlayStation)", ("046D:C266", "046D:C267"), **_PLAYSTATION),
    Modelo("Logitech G923 (Xbox)", ("046D:C26E", "046D:C26D"), **_XBOX),
    Modelo("Logitech Driving Force GT", ("046D:C29A",), embreagem=False),
    Modelo("Thrustmaster T150", ("044F:B677",), 1080, embreagem=False),
    Modelo("Thrustmaster TMX", ("044F:B67F",), embreagem=False),
    Modelo("Thrustmaster T248", ("044F:B696",)),
    Modelo("Thrustmaster T300 RS", ("044F:B66E", "044F:B66D", "044F:B66F"), 1080, embreagem=False),
    Modelo("Thrustmaster TX", ("044F:B669", "044F:B664"), embreagem=False),
    Modelo("Thrustmaster T500 RS", ("044F:B65E",), 1080),
    Modelo("PXN V99 / V10", ("11FF:3245",)),
)

# Reconhecidos sozinhos, mas sem preset próprio: usam o de "outro volante".
OUTROS = {
    "046D:C268": "Logitech PRO", "046D:C269": "Logitech PRO", "046D:C272": "Logitech PRO (Xbox)",
    "046D:C294": "Logitech Driving Force", "046D:C295": "Logitech MOMO Force",
    "046D:C298": "Logitech Driving Force Pro", "046D:CA03": "Logitech MOMO Racing",
    "044F:B691": "Thrustmaster TS-XW", "044F:B692": "Thrustmaster TS-XW",
    "044F:B689": "Thrustmaster TS-PC",
    "0EB7:0001": "Fanatec ClubSport V2", "0EB7:0004": "Fanatec ClubSport V2.5",
    "0EB7:0005": "Fanatec CSL Elite (PS4)", "0EB7:0006": "Fanatec Podium DD1",
    "0EB7:0007": "Fanatec Podium DD2", "0EB7:0011": "Fanatec CSR", "0EB7:0020": "Fanatec CSL DD",
    "0EB7:0197": "Fanatec Porsche", "0EB7:038E": "Fanatec ClubSport V1",
    "0EB7:0E03": "Fanatec CSL Elite",
    "346E:0000": "Moza R16 / R21", "346E:0002": "Moza R9", "346E:0004": "Moza R5",
    "346E:0005": "Moza R3", "346E:0006": "Moza R12",
    "346E:0010": "Moza R16 / R21", "346E:0012": "Moza R9", "346E:0014": "Moza R5",
    "346E:0015": "Moza R3", "346E:0016": "Moza R12",
    "11FF:1212": "PXN V12", "11FF:1112": "PXN V12 Lite", "11FF:1211": "PXN V12 Lite",
    "36E6:400F": "PXN VD6",
    "0483:0522": "Simagic", "0483:A355": "VRS DirectForce Pro",
    "16D0:0D5A": "Simucube 1", "16D0:0D5F": "Simucube 2 Ultimate", "16D0:0D60": "Simucube 2 Pro",
    "16D0:0D61": "Simucube 2 Sport",
    "2433:F300": "Asetek Invicta", "2433:F301": "Asetek Forte", "2433:F303": "Asetek La Prima",
    "3416:0301": "Cammus C5", "3416:0302": "Cammus C12",
}

_POR_ID = {i: m for m in MODELOS for i in m.ids}


def conhecido(aparelho):
    return aparelho in _POR_ID or aparelho in OUTROS


def nome(aparelho):
    """Nome do volante, ou "" se não for um dos conhecidos."""
    modelo = _POR_ID.get(aparelho)
    return modelo.nome if modelo else OUTROS.get(aparelho, "")


def mesmo_volante(a, b):
    """O mesmo modelo pode ter mais de um número, conforme a chave PS3/PS4/PC."""
    return a == b or bool(nome(a)) and nome(a) == nome(b)


def _do_modelo(modelo):
    return {"botoes": {**dict.fromkeys(CONFIG_PADRAO["botoes"]), **modelo.botoes},
            "botao_alternar": modelo.alternar, "botao_cambio": None, "graus_ghub": modelo.graus,
            "botao_piloto": None, "teclas": CONFIG_PADRAO["teclas"]}


GENERICO = Modelo("", ("*",))  # não é igual a nenhum: o preset dele nunca mexe nos botões


def borboletas(aparelho):
    """[subir, descer]: em todos os volantes da tabela, as borboletas são o RB e o LB."""
    botoes = _POR_ID.get(aparelho, GENERICO).botoes
    return [botoes.get("RB"), botoes.get("LB")]


def trocar_aparelho(cfg, novo):
    """Guarda o que é do volante anterior e carrega o do novo. True se o novo nunca foi usado."""
    if mesmo_volante(cfg["aparelho"], novo):
        cfg["aparelho"] = novo
        return False
    if cfg["aparelho"]:
        cfg["aparelhos"][cfg["aparelho"]] = {k: copy.deepcopy(cfg[k]) for k in LEMBRAR}
    salvo = cfg["aparelhos"].pop(novo, None)
    modelo = _POR_ID.get(novo, GENERICO)
    cfg.update(copy.deepcopy({**{k: CONFIG_PADRAO[k] for k in LEMBRAR}, "posicoes": list(modelo.posicoes),
                              "borboletas_botoes": borboletas(novo), **_do_modelo(modelo),
                              **(salvo or {})}))
    cfg["aparelho"] = novo
    return salvo is None


def presets_de_fabrica():
    """{nome: ajustes} de cada volante, com e sem câmbio, e um para qualquer outro."""
    prontos = {}
    for modelo in (*MODELOS, GENERICO):
        base = {**copy.deepcopy(CONFIG_PADRAO), **copy.deepcopy(REALISTA), **_do_modelo(modelo),
                "cambio_embreagem": modelo.embreagem, "volante": modelo.ids[0]}
        rotulo = ESTRELA + (modelo.nome or "Universal")
        if modelo.cambio != "junto":
            prontos[rotulo] = {**copy.deepcopy(base), "cambio_manual": False}
        if modelo.cambio:
            prontos[f"{rotulo} + Shifter"] = {**base, "cambio_manual": True}
    return prontos
