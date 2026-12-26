"""Preset em arquivo, para trocar com outras pessoas. O que vem de fora é conferido campo a campo."""
import copy
import json

from dispositivos import TECLAS
from mapeamento import BOTOES_XBOX, CONFIG_PADRAO, MAX_MARCHAS, MIN_MARCHAS
from presets import CHAVES, gravar_json
from versao import VERSAO
from volantes import ESTRELA

FORMATO = "volante-virtual-preset"
TAMANHO_MAXIMO = 64 * 1024
TAMANHO_NOME = 40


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


REGRAS = {
    "graus_ghub": _numero(40, 1080),
    "graus_total": _numero(90, 1080),
    "zona_morta_jogo": _numero(0, 40),
    "curva": _numero(1.0, 2.5),
    "embreagem_vira": lambda v: v == "" or isinstance(v, str) and v in BOTOES_XBOX,
    "botoes": _botoes,
    "botao_alternar": _botao,
    "tecla_alternar": _tecla,
    "cambio_manual": _logico,
    "cambio_embreagem": _logico,
    "tempo_neutro": _numero(0.3, 3.0),
    "botao_cambio": _botao,
    "tecla_cambio": _tecla,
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
    if preset["tecla_cambio"] == preset["tecla_alternar"]:
        preset["tecla_cambio"] = ""
    preset["volante"] = volante if isinstance(volante, str) and len(volante) <= 9 else ""
    return limpar_nome(dados.get("nome", "")) or limpar_nome(caminho.stem) or "Preset", preset
