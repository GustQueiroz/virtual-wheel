"""Preset em arquivo, para trocar com outras pessoas. O que vem de fora é conferido campo a campo."""
import copy
import json

from dispositivos import TECLADO, TECLAS
from mapeamento import (BOTOES_XBOX, CONFIG_PADRAO, CURVAS, MAX_MARCHAS, MIN_MARCHAS, RESPOSTA,
                        RESPOSTA_EMBREAGEM, RETA)
from presets import CHAVES, gravar_json
from versao import VERSAO
from volantes import ESTRELA

FORMATO = "volante-virtual-preset"
TAMANHO_MAXIMO = 64 * 1024
TAMANHO_NOME = 40
ATALHOS = ("tecla_alternar", "tecla_cambio", "tecla_piloto")


def _numero(minimo, maximo, inteiro=False):
    # type() em vez de isinstance: True e False contam como int. NaN falha nas comparações.
    return lambda v: type(v) in ((int,) if inteiro else (int, float)) and minimo <= v <= maximo


def _logico(v):
    return type(v) is bool


def _tecla(v):
    return v == "" or isinstance(v, str) and v in TECLAS


def _botao(v):
    return v is None or _numero(0, 31, inteiro=True)(v)


def _botoes(v):
    return isinstance(v, dict) and set(v) == set(CONFIG_PADRAO["botoes"]) and all(map(_botao, v.values()))


def _limites(v):
    valido = _numero(5, 100, inteiro=True)
    return isinstance(v, dict) and set(v) == {str(n) for n in range(MIN_MARCHAS, MAX_MARCHAS + 1)} \
        and all(isinstance(x, list) and len(x) == int(n) and all(map(valido, x)) for n, x in v.items())


def _curva(v):
    if not isinstance(v, dict) or set(v) != {"ligada", "pontos"} or not _logico(v["ligada"]):
        return False
    pontos, valido = v["pontos"], _numero(0, 100, inteiro=True)
    return isinstance(pontos, list) and len(pontos) == len(RETA) and all(map(valido, pontos)) \
        and pontos == sorted(pontos)


def _resposta(v):
    return isinstance(v, dict) and set(v) == set(CONFIG_PADRAO["resposta"]) and all(
        isinstance(r, dict) and set(r) == set(faixas) and all(_numero(*faixas[k])(r[k]) for k in faixas)
        for nome, r in v.items() for faixas in [RESPOSTA_EMBREAGEM if nome == "embreagem" else RESPOSTA])


def _teclas(v):
    return isinstance(v, list) and len(v) == len(CONFIG_PADRAO["teclas"]) and all(
        isinstance(x, list) and len(x) == 2 and _botao(x[0])
        and (x[1] == "" or isinstance(x[1], str) and x[1] in TECLADO) for x in v)


_POR_CENTO = _numero(0, 100)

REGRAS = {
    "graus_ghub": _numero(40, 1080),
    "graus_total": _numero(90, 1080),
    "zona_morta_jogo": _numero(0, 40),
    "curva": _numero(1.0, 2.5),
    "curvas": lambda v: isinstance(v, dict) and set(v) == set(CURVAS) and all(map(_curva, v.values())),
    "suavizacao": _numero(0, 200),
    "sens_esquerda": _numero(50, 200),
    "sens_direita": _numero(50, 200),
    "centro_neutro": _numero(0, 10),
    "forca_geral": _POR_CENTO,
    "mola": _POR_CENTO,
    "mola_firmeza": _POR_CENTO,
    "mola_volta": _POR_CENTO,
    "mola_volta_graus": _numero(1, 15),
    "peso": _POR_CENTO,
    "atrito": _POR_CENTO,
    "vibracao": _POR_CENTO,
    "forca_sempre": _logico,
    "resposta": _resposta,
    "embreagem_vira": lambda v: v == "" or isinstance(v, str) and v in BOTOES_XBOX,
    "botoes": _botoes,
    "botao_alternar": _botao,
    "tecla_alternar": _tecla,
    "cambio_manual": _logico,
    "cambio_embreagem": _logico,
    "tempo_neutro": _numero(0.3, 3.0),
    "botao_cambio": _botao,
    "tecla_cambio": _tecla,
    "tempo_troca": _numero(0, 1),
    "embreagem_progressiva": _logico,
    "borboletas": _logico,
    "auto_ligar": _logico,
    "piloto": _logico,
    "botao_piloto": _botao,
    "tecla_piloto": _tecla,
    "teclado": _logico,
    "teclas": _teclas,
    "freio_de_mao": lambda v: isinstance(v, str) and v in BOTOES_XBOX,
    "num_marchas": _numero(MIN_MARCHAS, MAX_MARCHAS, inteiro=True),
    "limites_marcha": _limites,
    "juntar_controle": _logico,
}


def limpar_nome(nome):
    """Tira o que não cabe em nome de preset, inclusive a estrela dos presets de fábrica."""
    return "".join(c for c in str(nome) if c.isprintable()).strip().lstrip(ESTRELA).strip()[:TAMANHO_NOME]


def exportar(caminho, nome, preset):
    gravar_json(caminho, {
        "formato": FORMATO, "app": VERSAO, "nome": limpar_nome(nome),
        "volante": preset.get("volante", ""), "ajustes": {k: preset[k] for k in CHAVES if k in preset}})


def importar(caminho):
    """(nome, preset) do arquivo. ValueError com o motivo se ele não servir."""
    if caminho.stat().st_size > TAMANHO_MAXIMO:
        raise ValueError("arquivo_grande")
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8-sig"))
    except (ValueError, RecursionError):
        raise ValueError("arquivo_outro") from None
    if not isinstance(dados, dict) or dados.get("formato") != FORMATO \
            or not isinstance(dados.get("ajustes"), dict):
        raise ValueError("arquivo_outro")
    ajustes, volante = dados["ajustes"], dados.get("volante", "")
    for chave in CHAVES:
        if chave in ajustes and not REGRAS[chave](ajustes[chave]):
            raise ValueError("arquivo_invalido")
    preset = {k: copy.deepcopy(ajustes.get(k, CONFIG_PADRAO[k])) for k in CHAVES}
    usadas = {""}
    for chave in ATALHOS:  # a mesma tecla não pode fazer duas coisas
        if preset[chave] in usadas:
            preset[chave] = ""
        usadas.add(preset[chave])
    preset["volante"] = volante if isinstance(volante, str) and len(volante) <= 9 else ""
    return limpar_nome(dados.get("nome", "")) or limpar_nome(caminho.stem) or "Preset", preset
