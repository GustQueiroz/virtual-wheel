"""Presets: conjuntos de ajustes com nome, guardados em presets.json."""
import copy
import json
import os

from mapeamento import CONFIG_PADRAO, MAX_MARCHAS
from volantes import DO_VOLANTE, G920, mesmo_volante, presets_de_fabrica

# Dizem respeito ao aparelho, não ao jogo: trocar de preset não pode desfazer uma calibração.
DO_APARELHO = {"centro", "centro_ajuste", "folga", "giro_pelo_app", "pedais", "posicoes",
               "borboletas_botoes", "preset_ativo", "idioma", "avisar_versao", "volante", "aparelho", "aparelhos",
               *(k for k in CONFIG_PADRAO if k.startswith("overlay"))}
CHAVES = [k for k in CONFIG_PADRAO if k not in DO_APARELHO]


def ler_json(caminho):
    """Conteúdo do arquivo, ou {} se não existe. Arquivo estragado é guardado com outro nome."""
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
        if isinstance(dados, dict):
            return dados
    except FileNotFoundError:
        return {}
    except ValueError:
        pass
    os.replace(caminho, caminho.with_suffix(".invalido.json"))
    return {}


def gravar_json(caminho, dados):
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(temporario, caminho)


def liberar_botao(cfg, indice):
    """Tira o botão do volante de qualquer função que ele tenha, exceto marcha."""
    for chave in ("botao_alternar", "botao_cambio", "botao_piloto"):
        if cfg[chave] == indice:
            cfg[chave] = None
    for nome, i in cfg["botoes"].items():
        if i == indice:
            cfg["botoes"][nome] = None
    cfg["teclas"] = [[None if i == indice else i, tecla] for i, tecla in cfg["teclas"]]


def migrar(dados):
    """Atualiza ajustes salvos quando o app só tinha 4 marchas. Devolve o próprio dicionário."""
    ordem = ("1", "2", "3", "R")
    antigas = dados.pop("botoes_marcha", None)
    if antigas and "posicoes" not in dados:
        posicoes = [antigas.get(m) for m in ordem]
        em_uso = {*posicoes, *dados.get("botoes", {}).values(),
                  dados.get("botao_alternar"), dados.get("botao_cambio")}
        dados["posicoes"] = posicoes + [None if i in em_uso else i
                                        for i in CONFIG_PADRAO["posicoes"][len(ordem):MAX_MARCHAS]]
    limites = dados.get("limites_marcha")
    if limites and "R" in limites:
        dados["limites_marcha"] = {**copy.deepcopy(CONFIG_PADRAO["limites_marcha"]),
                                   "4": [limites[m] for m in ordem]}
    return dados


class Presets:
    def __init__(self, caminho):
        self._caminho = caminho
        self._dados = {nome: migrar(p) for nome, p in ler_json(caminho).items()}
        self._fabrica = presets_de_fabrica()

    def nomes(self):
        return sorted(self._dados, key=str.casefold)

    def todos(self, aparelho=""):
        """Presets do usuário e depois os de fábrica, começando pelos do volante em uso."""
        return self.nomes() + sorted(
            self._fabrica, key=lambda n: not mesmo_volante(self._fabrica[n]["volante"], aparelho))

    def de_fabrica(self, nome):
        return nome in self._fabrica

    def obter(self, nome):
        return self._fabrica.get(nome) or self._dados.get(nome)

    def do_volante_em_uso(self, nome, cfg):
        # Até a versão 1.0 o preset não dizia de qual volante era, mas só podia ser do G920.
        return not cfg["aparelho"] or mesmo_volante(self.obter(nome).get("volante") or G920,
                                                    cfg["aparelho"])

    def _chaves(self, nome, cfg):
        """Preset feito em outro volante não mexe nos botões nem no ângulo do atual."""
        return CHAVES if self.do_volante_em_uso(nome, cfg) else [k for k in CHAVES if k not in DO_VOLANTE]

    def salvar(self, nome, cfg):
        self.guardar(nome, {**{k: copy.deepcopy(cfg[k]) for k in CHAVES}, "volante": cfg["aparelho"]})

    def guardar(self, nome, preset):
        self._dados[nome] = preset
        gravar_json(self._caminho, self._dados)

    def nome_livre(self, nome):
        """O próprio nome, ou com um número no fim se ele já estiver em uso."""
        livre, n = nome, 2
        while livre in self._dados:
            livre, n = f"{nome} ({n})", n + 1
        return livre

    def apagar(self, nome):
        self._dados.pop(nome, None)
        gravar_json(self._caminho, self._dados)

    def aplicar(self, nome, cfg):
        salvo = self.obter(nome)
        # Opção criada depois que o preset foi salvo volta ao padrão, em vez de herdar a atual.
        cfg.update({k: copy.deepcopy(salvo.get(k, CONFIG_PADRAO[k]))
                    for k in self._chaves(nome, cfg)})
        # As marchas podem ter sido reaprendidas depois que o preset foi salvo.
        for indice in cfg["posicoes"]:
            if indice is not None:
                liberar_botao(cfg, indice)

    def alterado(self, nome, cfg):
        """Há ajustes que não estão no preset? Ligar ou desligar o câmbio não conta."""
        salvo = self.obter(nome)
        return salvo is None or any(salvo.get(k, CONFIG_PADRAO[k]) != cfg[k]
                                    for k in self._chaves(nome, cfg) if k != "cambio_manual")
