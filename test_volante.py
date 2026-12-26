import copy
import ctypes
import json
import re
import tempfile
import unittest
from pathlib import Path

import dispositivos as disp
import volantes
from compartilhar import REGRAS, exportar, importar, limpar_nome
from idiomas import IDIOMAS, TEXTOS, ordinal, traduzir
from mapeamento import (BOTOES_XBOX, CONFIG_PADRAO, EIXOS, NEUTRO, Leitura, Pad, calibrar_pedal,
                        direcao, direcional, juntar, limites, marchas, montar, pedal,
                        posicao_alavanca)
from motor import Motor
from overlay import CANTOS
from presets import CHAVES, Presets, ler_json, migrar
from versao import VERSAO


def eixos(**k):
    return {**dict.fromkeys(EIXOS, 65535), "x": 32767, **k}


def engatar(cfg, marcha):
    """Bits dos botões com a alavanca nessa marcha."""
    return 0 if marcha is None else 1 << cfg["posicoes"][marchas(cfg).index(marcha)]


def config(**k):
    cfg = copy.deepcopy(CONFIG_PADRAO)
    cfg["pedais"]["acelerador"] = {"eixo": "z", "solto": 65535, "fundo": 0}
    cfg["pedais"]["freio"] = {"eixo": "r", "solto": 65535, "fundo": 0}
    cfg.update(k)
    return cfg


class Mapeamento(unittest.TestCase):
    def test_direcao_centro_e_batentes(self):
        cfg = config()
        self.assertEqual(direcao(32767, cfg), 0)
        self.assertEqual(direcao(65535, cfg), 1)
        self.assertEqual(direcao(0, cfg), -1)
        # 360 de 900 graus: o máximo chega a 40% do curso do volante
        self.assertAlmostEqual(direcao(32767 + int(32767 * 0.4), cfg), 1, places=3)
        self.assertLess(direcao(32767 + int(32767 * 0.35), cfg), 1)

    def test_direcao_sempre_crescente_e_sem_salto(self):
        for curva in (1.0, 1.7, 2.5):
            for zona in (0, 20, 40):
                cfg = config(curva=curva, zona_morta_jogo=zona)
                s = [direcao(v, cfg) for v in range(0, 65536, 16)]
                self.assertTrue(all(b >= a for a, b in zip(s, s[1:])))
                self.assertLess(max(b - a for a, b in zip(s, s[1:])), 0.03)

    def test_pedal_invertido_e_combinado(self):
        inv = {"eixo": "z", "solto": 65535, "fundo": 0}
        self.assertEqual([pedal(v, inv) for v in (65535, 0)], [0, 1])
        self.assertAlmostEqual(pedal(32767, inv), 0.5, places=2)
        comb = {"eixo": "z", "solto": 32767, "fundo": 65535}
        self.assertEqual(pedal(0, comb), 0)
        self.assertEqual(pedal(1, None), 0)

    def test_direcional(self):
        b = BOTOES_XBOX
        self.assertEqual(direcional(65535), 0)
        self.assertEqual(direcional(0), b["Cima"])
        self.assertEqual(direcional(4500), b["Cima"] | b["Direita"])
        self.assertEqual(direcional(18000), b["Baixo"])
        self.assertEqual(direcional(27000), b["Esquerda"])
        self.assertEqual(direcional(31500), b["Cima"] | b["Esquerda"])

    def test_montar(self):
        pad = montar(Leitura(eixos(z=0), 0b10001), config())
        self.assertEqual((pad.rt, pad.lt, pad.lx), (255, 0, 0))
        self.assertEqual(pad.botoes, BOTOES_XBOX["A"] | BOTOES_XBOX["RB"])
        cfg = config(embreagem_vira="RB")
        cfg["pedais"]["embreagem"] = {"eixo": "u", "solto": 65535, "fundo": 0}
        self.assertEqual(montar(Leitura(eixos(u=0)), cfg).botoes, BOTOES_XBOX["RB"])

    def test_cambio_manual(self):
        cfg = config(cambio_manual=True)
        def saida(marcha, **k):
            leitura = Leitura(eixos(**k), engatar(cfg, marcha))
            return montar(leitura, cfg, posicao_alavanca(leitura, cfg))

        fundo, meio = 0, 32767
        for marcha, limite in (("1", 51), ("2", 102), ("3", 255)):
            pad = saida(marcha, z=fundo)
            self.assertEqual((pad.rt, pad.lt), (limite, 0))
            self.assertAlmostEqual(saida(marcha, z=meio).rt, limite / 2, delta=1)
            self.assertEqual((saida(marcha, r=fundo).rt, saida(marcha, r=fundo).lt), (0, 255))
        # ré: acelerador vira freio/ré do jogo, e o freio vira acelerador
        self.assertEqual((saida("R", z=fundo).rt, saida("R", z=fundo).lt), (0, 255))
        self.assertEqual((saida("R", r=fundo).rt, saida("R", r=fundo).lt), (255, 0))
        # ponto morto: não acelera, mas freia
        self.assertEqual((saida(None, z=fundo).rt, saida(None, r=fundo).lt), (0, 255))

    def test_cambio_desligado_ignora_marcha(self):
        cfg = config()
        for indice in cfg["posicoes"]:
            leitura = Leitura(eixos(z=0), 1 << indice)
            pad = montar(leitura, cfg, posicao_alavanca(leitura, cfg))
            self.assertEqual((pad.rt, pad.lt), (255, 0))

    def test_juntar(self):
        self.assertEqual(juntar(Pad(1, 0, 255, 9000), Pad(2, 40, 10, -300, 5, 6, -7)),
                         Pad(3, 40, 255, 9000, 5, 6, -7))

    def test_calibrar_ignora_primeira_leitura_falsa(self):
        falsa = {**eixos(), "z": 32767, "r": 32767, "u": 32767}
        curso = [eixos(r=v) for v in (65535, 30000, 0, 20000, 65535)]
        self.assertEqual(calibrar_pedal([falsa, *curso]), {"eixo": "r", "solto": 65535, "fundo": 0})

    def test_calibrar_recusa_parado_vazio_e_volante(self):
        self.assertIsNone(calibrar_pedal([]))
        self.assertIsNone(calibrar_pedal([eixos()] * 5))
        self.assertIsNone(calibrar_pedal([eixos(x=0), eixos(x=65535), eixos()]))


class Protocolo(unittest.TestCase):
    def test_codigos_e_tamanhos_do_vigem(self):
        self.assertEqual([disp.PLUGAR, disp.DESPLUGAR, disp.VERSAO, disp.ESPERAR],
                         [0x2AA004, 0x2AA008, 0x2AA00C, 0x2AA010])
        self.assertEqual(disp.ENVIAR, 0x2AA808)
        tamanhos = [ctypes.sizeof(t) for t in (disp._Simples, disp._Plugar, disp._Enviar)]
        self.assertEqual(tamanhos, [8, 16, 20])

    def test_gatilho_do_controle_fisico_vai_ate_255(self):
        self.assertEqual(disp._XEstado(rt=255).rt, 255)

    def test_estruturas_do_winmm(self):
        self.assertEqual(ctypes.sizeof(disp._JoyInfo), 52)
        self.assertEqual(ctypes.sizeof(disp._JoyCaps), 728)


class VolanteFalsoWinmm(disp.Volante):
    def __init__(self, leituras):
        super().__init__()
        self.fila = iter(leituras)

    def _buscar(self):
        return volantes.G920, 0

    def _ler_bruto(self, _i):
        return next(self.fila)


class PrimeiroMovimento(unittest.TestCase):
    def test_ignora_ate_mexer(self):
        falso = lambda: Leitura(eixos(z=32767))
        v = VolanteFalsoWinmm([falso(), falso(), Leitura(eixos()), None])
        self.assertIsNone(v.ler())
        self.assertIsNone(v.ler())
        self.assertEqual(v.ler().eixos["z"], 65535)
        self.assertIsNone(v.ler())
        self.assertFalse(v.conectado)

    def test_filtra_tremor(self):
        posicoes = (40000, 40009, 39992, 40016)
        v = VolanteFalsoWinmm([Leitura(eixos()), *(Leitura(eixos(x=x)) for x in posicoes)])
        v.ler()
        self.assertEqual([v.ler().eixos["x"] for _ in range(4)], [40000, 40000, 40000, 40016])


class Reconexao(unittest.TestCase):
    G29, MOZA, CONTROLE = "046D:C24F", "346E:0004", "3537:1040"

    def setUp(self):
        self.ligados = {}
        self.cfg = {"volante": "", "aparelho": ""}
        self.v = disp.Volante(self.cfg)
        self.v.ESPERA = 0
        self.v._ligados = lambda: dict(self.ligados)
        self.v._ler_bruto = lambda i: self.leitura if i in self.ligados.values() else None
        self.leitura = Leitura(eixos())

    def _mexer(self):
        self.v.ler()
        self.leitura = Leitura(eixos(x=self.leitura.eixos["x"] + 500))
        return self.v.ler()

    def test_volta_sozinho_mesmo_em_outra_posicao(self):
        self.assertIsNone(self.v.ler())
        self.assertFalse(self.v.caiu)  # nunca esteve ligado: não é queda
        self.ligados = {volantes.G920: 0}
        self.assertIsNotNone(self._mexer())
        for posicao in (3, 1, 0):
            self.ligados = {}
            self.assertIsNone(self.v.ler())
            self.assertEqual((self.v.caiu, self.v.conectado), (True, False))
            self.ligados = {volantes.G920: posicao}
            self.assertIsNone(self.v.ler())  # valores falsos até o primeiro movimento
            self.assertEqual((self.v.caiu, self.v.conectado), (False, True))
            self.assertIsNotNone(self._mexer())

    def test_escolha_do_volante(self):
        self.ligados = {self.CONTROLE: 0}
        self.v.ler()
        self.assertFalse(self.v.conectado)  # aparelho desconhecido só com escolha na tela
        self.ligados = {self.CONTROLE: 0, self.MOZA: 1, self.G29: 2}
        self.cfg["aparelho"] = self.G29     # o último usado tem preferência
        self.v.ler()
        self.assertEqual(self.v.aparelho, self.G29)
        self.cfg["volante"] = self.CONTROLE
        self.v.ler()
        self.assertEqual((self.v.aparelho, self.v.caiu), (self.CONTROLE, False))
        self.cfg["volante"] = "1234:5678"   # escolhido, mas desligado: não usa outro no lugar
        self.v.ler()
        self.assertFalse(self.v.conectado)

    def test_listar_nao_troca_o_volante_em_uso(self):
        self.ligados = {volantes.G920: 0}
        self._mexer()
        self.ligados = {self.CONTROLE: 0, volantes.G920: 1}
        self.assertEqual(self.v.listar(), [self.CONTROLE, volantes.G920])
        self.assertIsNotNone(self.v.ler())
        self.assertEqual(self.v._id, 1)


class FalsoVolante:
    conectado = True
    leitura = None

    def ler(self):
        return self.leitura


class FalsoVirtual:
    def __init__(self):
        self.enviados, self.falhar, self.fechado = [], False, False
        self.indice, self.pronto = 0, True

    def enviar(self, pad):
        if self.falhar:
            raise OSError("caiu")
        if self.pronto:
            self.enviados.append(pad)
        return self.pronto

    def fechar(self):
        self.fechado = True


class Fluxo(unittest.TestCase):
    def setUp(self):
        self.volante, self.virtual = FalsoVolante(), FalsoVirtual()
        self.teclas, self.fisicos, self.agora = set(), {}, 100.0
        self.m = Motor(config(), self.volante, lambda: self.virtual,
                       lambda i: self.fisicos.get(i), lambda t: t in self.teclas,
                       lambda: self.agora)

    def test_desligado_fica_neutro_e_tecla_alterna_uma_vez(self):
        self.volante.leitura = Leitura(eixos(z=0))
        self.m.passo()
        self.assertEqual(self.virtual.enviados, [NEUTRO])
        self.teclas.add("F7")
        for _ in range(5):
            self.m.passo()
        self.assertTrue(self.m.ligado)
        self.assertEqual([p.rt for p in self.virtual.enviados], [0, 255])  # sem repetição
        self.teclas.clear()
        self.m.passo()
        self.teclas.add("F7")
        self.m.passo()
        self.assertEqual(self.virtual.enviados[-1], NEUTRO)

    def test_botao_do_volante_alterna(self):
        self.volante.leitura = Leitura(eixos(), 1 << 10)
        self.m.passo()
        self.assertTrue(self.m.ligado)

    def test_tecla_do_cambio_e_botao_seguro_nao_repete(self):
        self.teclas.add("F6")
        for _ in range(3):
            self.m.passo()
        self.assertTrue(self.m.cfg["cambio_manual"])
        self.assertFalse(self.m.ligado)

    def _dirigir(self, marcha=None, embreagem=False, acelerador=True, freio=False):
        cfg = self.m.cfg
        self.volante.leitura = Leitura(
            eixos(z=0 if acelerador else 65535, r=0 if freio else 65535, u=0 if embreagem else 65535),
            engatar(cfg, marcha))
        self.m.passo()
        return self.m.saida.rt, self.m.saida.lt

    def _ligar_cambio(self, embreagem):
        self.m.ligado = True
        self.m.cfg.update(cambio_manual=True, cambio_embreagem=embreagem)
        self.m.cfg["pedais"]["embreagem"] = {"eixo": "u", "solto": 65535, "fundo": 0}

    def test_sem_embreagem_troca_direto(self):
        self._ligar_cambio(embreagem=False)
        self.assertEqual(self._dirigir("1"), (51, 0))
        self.assertEqual(self._dirigir("2"), (102, 0))
        self.assertEqual(self._dirigir(None), (0, 0))
        self.assertEqual(self._dirigir("3", embreagem=True), (255, 0))  # o pedal não interfere

    def test_com_embreagem_so_troca_pisando(self):
        self._ligar_cambio(embreagem=True)
        self.assertEqual(self._dirigir("1"), (51, 0))                  # já estava engatada
        self.assertEqual(self._dirigir(None), (51, 0))                 # tirou sem pisar: segue na 1ª
        self.assertEqual(self._dirigir("2"), (51, 0))                  # engatou sem pisar: segue na 1ª
        self.assertEqual(self._dirigir("2", embreagem=True), (0, 0))   # pisou: motor solto
        self.assertEqual(self.m.cambio.marcha, "2")
        self.assertEqual(self._dirigir("2"), (102, 0))                 # soltou o pedal: 2ª
        self._dirigir(None, embreagem=True)
        self.assertEqual(self._dirigir(None), (0, 0))                  # ponto morto de verdade
        self.assertEqual(self._dirigir("R"), (0, 0))                   # ré também exige o pedal
        self._dirigir("R", embreagem=True)
        self.assertEqual(self._dirigir("R"), (0, 255))

    def _parar_no_neutro(self, segundos=5, **k):
        self._dirigir(None, **k)
        self.agora += segundos
        return self._dirigir(None, **k)

    CHEIO = {"1": (51, 0), "2": (102, 0), "3": (255, 0), "R": (0, 255)}

    def test_do_ponto_morto_so_entram_primeira_e_re(self):
        self._ligar_cambio(embreagem=False)
        for marcha in "123R":
            self._parar_no_neutro()
            entra = marcha in "1R"
            self.assertEqual(self._dirigir(marcha), self.CHEIO[marcha] if entra else (0, 0), marcha)
            self.assertEqual(self.m.cambio.recusada, None if entra else marcha)
            # recusada: nem o freio funciona, e insistir não adianta
            self.agora += 10
            if not entra:
                self.assertEqual(self._dirigir(marcha, freio=True), (0, 0))

    def test_de_qualquer_marcha_para_qualquer_outra_cruzando_o_neutro(self):
        for embreagem in (False, True):
            for de in "123R":
                for para in "123R":
                    if de == para:
                        continue
                    self.setUp()
                    self._ligar_cambio(embreagem)
                    self._dirigir(de)
                    self.assertEqual(self._dirigir(de), self.CHEIO[de])
                    for _ in range(9):  # 0,9 s cruzando o neutro
                        self._dirigir(None, embreagem=embreagem)
                        self.agora += 0.1
                    self._dirigir(para, embreagem=embreagem)
                    self.assertEqual(self._dirigir(para), self.CHEIO[para], (embreagem, de, para))

    def test_todas_as_quantidades_de_marchas(self):
        for n in range(2, 8):
            self.setUp()
            self._ligar_cambio(embreagem=False)
            cfg = self.m.cfg
            cfg["num_marchas"] = n
            nomes = marchas(cfg)
            self.assertEqual((len(nomes), nomes[0], nomes[-1], len(limites(cfg))), (n, "1", "R", n))
            for de in nomes:
                self._parar_no_neutro()
                entrou = self._dirigir(de) != (0, 0)
                self.assertEqual(entrou, de in ("1", "R"), (n, de))
                for para in nomes:
                    self._dirigir("1")
                    self._dirigir(None)
                    cheio = round(limites(cfg)[nomes.index(para)] / 100 * 255)
                    esperado = (0, cheio) if para == "R" else (cheio, 0)
                    self.assertEqual(self._dirigir(para), esperado, (n, para))

    def test_posicao_sem_uso_e_ponto_morto(self):
        self._ligar_cambio(embreagem=False)
        self._dirigir("1")
        for indice in self.m.cfg["posicoes"][4:]:
            self.volante.leitura = Leitura(eixos(z=0), 1 << indice)
            self.m.passo()
            self.assertEqual((self.m.saida.rt, self.m.cambio.marcha), (0, None))

    def test_mudar_quantidade_com_marcha_engatada(self):
        self._ligar_cambio(embreagem=True)
        self.assertEqual(self._dirigir("R"), (0, 255))
        alavanca = self.volante.leitura
        self.m.cfg["num_marchas"] = 7  # a mesma posição deixa de ser a ré e vira a 4ª
        self.volante.leitura = alavanca
        self.m.passo()
        self.assertEqual((self.m.cambio.marcha, self.m.saida.rt, self.m.saida.lt), ("4", 153, 0))

    def test_recusada_sai_pela_primeira_e_nao_por_outra(self):
        self._ligar_cambio(embreagem=False)
        self._parar_no_neutro()
        self._dirigir("2")
        self._dirigir(None)
        self.assertEqual(self._dirigir("3"), (0, 0))      # 2ª recusada não serve de passagem
        self.assertEqual(self._dirigir(None, freio=True), (0, 255))  # no neutro o freio volta
        self.assertEqual(self._dirigir("1"), (51, 0))
        self._dirigir(None)
        self.assertEqual(self._dirigir("3"), (255, 0))    # da 1ª direto para a 3ª

    def test_com_embreagem_ponto_morto_tambem_recusa(self):
        self._ligar_cambio(embreagem=True)
        self._parar_no_neutro(embreagem=True)
        self.assertEqual(self._dirigir("3"), (0, 0))      # nem pisou: continua no ponto morto
        self.assertIsNone(self.m.cambio.recusada)
        self._dirigir("3", embreagem=True)
        self.assertEqual(self.m.cambio.recusada, "3")
        self.assertEqual(self._dirigir("3", freio=True), (0, 0))
        self._dirigir("1", embreagem=True)
        self.assertEqual(self._dirigir("1"), (51, 0))

    def test_soltar_embreagem_cedo_nao_perde_a_troca(self):
        self._ligar_cambio(embreagem=True)
        self._dirigir("1")
        self._dirigir(None, embreagem=True)
        self.agora += 0.3
        self.assertEqual(self._dirigir("3"), (0, 0))      # chegou na 3ª já sem o pedal
        self.agora += 5
        self._dirigir("3")
        self._dirigir("3", embreagem=True)                # pisou de novo: a troca vale
        self.assertEqual(self._dirigir("3"), (255, 0))

    def test_ligar_o_cambio_com_marcha_engatada(self):
        self._ligar_cambio(embreagem=False)
        self.m.cfg["cambio_manual"] = False
        self._parar_no_neutro()
        self._dirigir("3")
        self.m.cfg["cambio_manual"] = True
        self.assertEqual(self._dirigir("3"), (255, 0))

    def test_freio_funciona_com_embreagem_pisada(self):
        self._ligar_cambio(embreagem=True)
        self.assertEqual(self._dirigir("1", embreagem=True, freio=True), (0, 255))
        self.assertEqual(self._dirigir("R", embreagem=True, freio=True), (255, 0))

    def test_embreagem_sem_calibrar_nao_trava_o_cambio(self):
        self._ligar_cambio(embreagem=True)
        self.m.cfg["pedais"]["embreagem"] = None
        self.assertEqual([self._dirigir(x) for x in ("1", "2")], [(51, 0), (102, 0)])

    def test_embreagem_do_cambio_nao_aperta_outro_botao(self):
        self._ligar_cambio(embreagem=True)
        self.m.cfg["embreagem_vira"] = "RB"
        self._dirigir("1", embreagem=True)
        self.assertEqual(self.m.saida.botoes, 0)
        self.m.cfg["cambio_embreagem"] = False
        self._dirigir("1", embreagem=True)
        self.assertEqual(self.m.saida.botoes, BOTOES_XBOX["RB"])

    def test_reconectar_vale_a_posicao_da_alavanca(self):
        self._ligar_cambio(embreagem=True)
        self._dirigir("1")
        self.volante.leitura = None
        self.m.passo()
        self.assertEqual(self._dirigir("3"), (255, 0))

    def test_aprender_botao_de_alternar_nao_dispara_na_hora(self):
        self.m.cfg["botao_alternar"] = None
        self.m.pausado = True
        self.volante.leitura = Leitura(eixos(), 1 << 10)
        self.m.passo()
        self.m.cfg["botao_alternar"], self.m.pausado = 10, False
        self.m.passo()
        self.assertFalse(self.m.ligado)

    def test_desconectar_dirigindo_solta_tudo(self):
        self.m.ligado = True
        self.volante.leitura = Leitura(eixos(z=0, x=60000))
        self.m.passo()
        self.volante.leitura = None
        self.m.passo()
        self.assertEqual(self.virtual.enviados[-1], NEUTRO)

    def test_controle_fisico_passa_com_volante_desligado_e_nunca_le_o_virtual(self):
        self.fisicos = {0: Pad(lx=1), 1: Pad(ry=5000)}
        self.m.passo()
        self.m.procurar_controles()
        self.assertEqual(self.m.controles, [1])
        self.m.passo()
        self.assertEqual(self.virtual.enviados[-1], Pad(ry=5000))

    def test_calibracao_nao_vaza_para_o_jogo(self):
        self.m.ligado = True
        self.m.amostras = []
        self.volante.leitura = Leitura(eixos(z=0))
        self.m.passo()
        self.assertEqual(self.virtual.enviados, [NEUTRO])
        self.assertEqual(len(self.m.amostras), 1)

    def test_reenvia_quando_driver_nao_esta_pronto(self):
        self.virtual.pronto = False
        self.m.passo()
        self.assertEqual(self.virtual.enviados, [])
        self.virtual.pronto = True
        self.m.passo()
        self.assertEqual(self.virtual.enviados, [NEUTRO])
        self.assertFalse(self.virtual.fechado)

    def test_nao_le_controles_sem_saber_a_posicao_do_virtual(self):
        self.virtual.indice = None
        self.fisicos = {0: Pad(rt=255)}
        self.m.passo()
        self.m.procurar_controles()
        self.assertEqual(self.m.controles, [])

    def test_recria_controle_virtual_se_cair(self):
        self.m.passo()
        velho, velho.falhar = self.virtual, True
        self.m.ligado = True
        self.volante.leitura = Leitura(eixos(z=0))
        self.m.passo()
        self.assertTrue(velho.fechado)
        self.virtual, self.m._proxima_tentativa = FalsoVirtual(), 0
        self.m.passo()
        self.assertEqual(self.virtual.enviados[-1].rt, 255)

    def test_sem_driver(self):
        def sem():
            raise disp.SemDriver
        m = Motor(config(), self.volante, sem, lambda i: None, lambda t: False)
        m.passo()
        self.assertTrue(m.sem_driver)


class PresetsEmDisco(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = Path(pasta.name) / "presets.json"

    def test_salvar_reabrir_e_aplicar(self):
        cfg = config(graus_total=800, curva=1.5, cambio_manual=True)
        cfg["num_marchas"] = 5
        limites(cfg)[0] = 30
        Presets(self.arquivo).salvar("GTA V", cfg)
        limites(cfg)[0] = 99  # mexer depois não altera o que foi salvo
        outro = config()
        p = Presets(self.arquivo)
        self.assertEqual(p.nomes(), ["GTA V"])
        self.assertTrue(p.alterado("GTA V", outro))
        p.aplicar("GTA V", outro)
        self.assertEqual((outro["graus_total"], outro["curva"], outro["cambio_manual"],
                          marchas(outro), limites(outro)[0]),
                         (800, 1.5, True, ("1", "2", "3", "4", "R"), 30))
        self.assertFalse(p.alterado("GTA V", outro))
        outro["cambio_manual"] = False
        self.assertFalse(p.alterado("GTA V", outro))
        p.apagar("GTA V")
        self.assertEqual(Presets(self.arquivo).nomes(), [])

    def test_nao_desfaz_calibracao_nem_marchas(self):
        cfg, p = config(), Presets(self.arquivo)
        p.salvar("a", cfg)
        cfg["centro"] = 32000
        cfg["pedais"]["freio"] = {"eixo": "u", "solto": 1, "fundo": 2}
        cfg["posicoes"][0] = 9  # 9 era o LS no preset
        antes = copy.deepcopy(cfg)
        p.aplicar("a", cfg)
        cfg["idioma"] = antes["idioma"] = "fr"
        for chave in ("centro", "pedais", "posicoes", "idioma"):
            self.assertEqual(cfg[chave], antes[chave])
        self.assertIsNone(cfg["botoes"]["LS"])

    ANTIGO = {"botoes_marcha": {"1": 12, "2": 13, "3": 14, "R": 15},
              "limites_marcha": {"1": 25, "2": 45, "3": 90, "R": 80},
              "botoes": {"A": 0}, "botao_alternar": 10, "botao_cambio": 17}

    def test_migra_config_de_quatro_marchas(self):
        novo = migrar(copy.deepcopy(self.ANTIGO))
        self.assertNotIn("botoes_marcha", novo)
        self.assertEqual(novo["posicoes"], [12, 13, 14, 15, 16, None, 11])  # 17 já tinha outra função
        self.assertEqual(novo["limites_marcha"]["4"], [25, 45, 90, 80])
        self.assertEqual(novo["limites_marcha"]["7"], CONFIG_PADRAO["limites_marcha"]["7"])
        self.assertEqual(migrar(copy.deepcopy(novo)), novo)

    def test_migra_preset_antigo(self):
        self.arquivo.write_text(json.dumps({"velho": self.ANTIGO}), encoding="utf-8")
        cfg = config(num_marchas=7)
        Presets(self.arquivo).aplicar("velho", cfg)
        self.assertEqual((cfg["num_marchas"], limites(cfg)), (4, [25, 45, 90, 80]))

    def test_preset_antigo_sem_a_opcao_volta_ao_padrao(self):
        p = Presets(self.arquivo)
        p.salvar("a", config())
        del p._dados["a"]["cambio_embreagem"]
        cfg = config(cambio_embreagem=True)
        self.assertTrue(p.alterado("a", cfg))
        p.aplicar("a", cfg)
        self.assertFalse(cfg["cambio_embreagem"])

    def test_arquivo_estragado_e_preservado(self):
        self.arquivo.write_text("{quebrado", encoding="utf-8")
        self.assertEqual(ler_json(self.arquivo), {})
        self.assertEqual(self.arquivo.with_suffix(".invalido.json").read_text(encoding="utf-8"),
                         "{quebrado")


class Volantes(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.p = Presets(Path(self.pasta.name) / "presets.json")

    def test_tabela_sem_repeticao(self):
        ids = [i for m in volantes.MODELOS for i in m.ids] + list(volantes.OUTROS)
        self.assertEqual(len(ids), len(set(ids)))
        for m in volantes.MODELOS:
            em_uso = [i for i in (*m.botoes.values(), m.alternar, *m.posicoes) if i is not None]
            self.assertEqual(len(em_uso), len(set(em_uso)), m.nome)
            self.assertTrue(all(0 <= i < 32 for i in em_uso), m.nome)
            self.assertLessEqual(set(m.botoes), set(CONFIG_PADRAO["botoes"]), m.nome)
            self.assertEqual(m.cambio != "", None not in m.posicoes, m.nome)
            for i in m.ids:
                self.assertRegex(i, r"^[0-9A-F]{4}:[0-9A-F]{4}$")

    def test_presets_de_fabrica_sao_validos_e_partem_do_realista(self):
        prontos = volantes.presets_de_fabrica()
        self.assertGreater(len(prontos), 15)
        for nome, preset in prontos.items():
            for chave in CHAVES:
                self.assertTrue(REGRAS[chave](preset[chave]), (nome, chave))
            self.assertEqual((preset["graus_total"], preset["curva"], limites(preset)),
                             (600, 1.5, [25, 40, 55, 75, 100, 100]), nome)
            self.assertEqual(preset["cambio_manual"], nome.endswith("+ Shifter"), nome)
        for chave in REGRAS:
            self.assertIn(chave, CHAVES)

    def test_trocar_de_volante_e_voltar_nao_perde_nada(self):
        cfg = config(aparelho=volantes.G920, centro=32100)
        cfg["posicoes"][4], cfg["botoes"]["A"] = 20, 21
        antes = {k: copy.deepcopy(cfg[k]) for k in volantes.LEMBRAR}
        self.assertTrue(volantes.trocar_aparelho(cfg, "046D:C24F"))
        self.assertEqual((cfg["botoes"]["X"], cfg["botao_alternar"], cfg["posicoes"][6]), (1, 24, 18))
        self.assertEqual((cfg["pedais"]["acelerador"], cfg["centro"]), (None, 32767))
        cfg["centro"] = 33000
        self.assertFalse(volantes.trocar_aparelho(cfg, "046D:C260"))  # o mesmo G29, com a chave em PS4
        self.assertEqual((cfg["centro"], cfg["aparelho"]), (33000, "046D:C260"))
        self.assertFalse(volantes.trocar_aparelho(cfg, volantes.G920))
        self.assertEqual({k: cfg[k] for k in volantes.LEMBRAR}, antes)
        json.dumps(cfg)  # precisa caber no config.json

    def test_volante_desconhecido_comeca_sem_botoes(self):
        cfg = config(aparelho=volantes.G920)
        self.assertTrue(volantes.trocar_aparelho(cfg, "1234:5678"))
        self.assertEqual(set(cfg["botoes"].values()) | set(cfg["posicoes"]), {None})
        self.assertEqual(montar(Leitura(eixos(), 0xFFFFFFFF), cfg).botoes, 0)
        self.assertEqual(CONFIG_PADRAO["pedais"]["acelerador"], None)

    def test_preset_de_outro_volante_mantem_os_botoes(self):
        cfg = config(aparelho=volantes.G920)
        antes = {k: copy.deepcopy(cfg[k]) for k in volantes.DO_VOLANTE}
        for nome in ("★ Thrustmaster T300 RS", "★ Logitech G29 + Shifter", "★ Universal"):
            self.p.aplicar(nome, cfg)
            self.assertEqual({k: cfg[k] for k in volantes.DO_VOLANTE}, antes, nome)
            self.assertEqual(cfg["graus_total"], 600)
            self.assertFalse(self.p.alterado(nome, cfg))
            self.assertFalse(self.p.do_volante_em_uso(nome, cfg))
        cfg["botoes"]["A"] = None
        self.p.aplicar("★ Logitech G920 + Shifter", cfg)
        self.assertEqual((cfg["botoes"]["A"], cfg["cambio_manual"], cfg["num_marchas"]), (0, True, 6))

    def test_presets_do_volante_em_uso_vem_primeiro(self):
        self.p.salvar("meu", config())
        self.assertEqual(self.p.todos("046D:C24F")[:3],
                         ["meu", "★ Logitech G29", "★ Logitech G29 + Shifter"])
        self.assertEqual(self.p.nomes(), ["meu"])


class Compartilhar(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = Path(pasta.name) / "x.json"
        self.preset = {**{k: copy.deepcopy(CONFIG_PADRAO[k]) for k in CHAVES}, "volante": volantes.G920}

    def _com(self, **mudancas):
        exportar(self.arquivo, "Meu", self.preset)
        dados = json.loads(self.arquivo.read_text(encoding="utf-8"))
        dados["ajustes"].update(mudancas)
        self.arquivo.write_text(json.dumps(dados), encoding="utf-8")
        return importar(self.arquivo)

    def test_ida_e_volta(self):
        self.preset.update(curva=1.7, num_marchas=7)
        exportar(self.arquivo, "★ Ação / GTA", self.preset)
        self.assertEqual(importar(self.arquivo), ("Ação / GTA", self.preset))

    def test_nao_exporta_nada_do_computador(self):
        exportar(self.arquivo, "Meu", config(aparelho=volantes.G920))
        dados = json.loads(self.arquivo.read_text(encoding="utf-8"))
        self.assertEqual(set(dados), {"formato", "app", "nome", "volante", "ajustes"})
        self.assertEqual(set(dados["ajustes"]), set(CHAVES))

    def test_opcao_que_falta_vira_padrao_e_desconhecida_some(self):
        nome, preset = self._com(inventada={"a": 1})
        self.assertEqual(set(preset), {*CHAVES, "volante"})
        self.arquivo.write_text('{"formato": "volante-virtual-preset", "ajustes": {}}', encoding="utf-8")
        nome, preset = importar(self.arquivo)
        self.assertEqual((nome, preset["curva"], preset["volante"]), ("x", 1.0, ""))

    def test_recusa_valores_que_quebrariam_o_app(self):
        ruins = dict(curva=[0, float("nan"), "1", True, None], graus_total=[0, 1e999, -5],
                     num_marchas=[1, 8, 4.0], tecla_alternar=["Q", 5, []], embreagem_vira=["ZZ", {}],
                     botoes=[{}, {"A": 1}, {**CONFIG_PADRAO["botoes"], "A": 99}, None],
                     limites_marcha=[{}, {**CONFIG_PADRAO["limites_marcha"], "4": [1, 2]}, []],
                     cambio_manual=[1, "sim"], botao_alternar=[-1, 32, "3", True])
        for chave, valores in ruins.items():
            for valor in valores:
                with self.assertRaises(ValueError, msg=(chave, valor)) as erro:
                    self._com(**{chave: valor})
                self.assertIn(str(erro.exception), TEXTOS)

    def test_recusa_arquivo_que_nao_e_preset(self):
        for conteudo in (b"", b"oi", b"[]", b"{}", b"\xff\xfe\x00", b"[" * 60000, b" " * 70000,
                         b'{"formato": "volante-virtual-preset", "ajustes": []}'):
            self.arquivo.write_bytes(conteudo)
            with self.assertRaises(ValueError) as erro:
                importar(self.arquivo)
            self.assertIn(str(erro.exception), TEXTOS)

    def test_nome_limpo(self):
        self.assertEqual(limpar_nome("  ★ Meu\n\x00preset  "), "Meupreset")
        self.assertEqual(len(limpar_nome("a" * 500)), 40)
        self.assertEqual(limpar_nome("★ "), "")


class Idiomas(unittest.TestCase):
    def test_todos_os_textos_em_todos_os_idiomas(self):
        for chave, textos in TEXTOS.items():
            self.assertEqual(len(textos), len(IDIOMAS), chave)
            self.assertTrue(all(x.strip() for x in textos), chave)
            campos = [sorted(re.findall(r"{(\w+)}", x)) for x in textos]
            self.assertTrue(all(c == campos[0] for c in campos), chave)

    def test_chaves_usadas_na_tela_existem(self):
        codigo = Path(__file__).with_name("app.py").read_text(encoding="utf-8")
        usadas = set(re.findall(r'self\.t\("(\w+)"', codigo))
        usadas |= set(re.findall(r'_estado\(self\.\w+, "(\w+)"', codigo))
        usadas |= {f"{c}{s}" for c in re.findall(r'_ajuste\(f, "(\w+)"', codigo) for s in ("", "_dica")}
        self.assertGreater(len(usadas), 60)
        self.assertEqual(usadas - set(TEXTOS), set())

    def test_traduzir_e_ordinais(self):
        self.assertEqual(traduzir("en", "botao", n=3), "Button 3")
        self.assertEqual(traduzir("fr", "[WinError 5] {x}"), "[WinError 5] {x}")
        self.assertEqual([ordinal("en", n) for n in (1, 2, 3, 4, 7)], ["1st", "2nd", "3rd", "4th", "7th"])
        self.assertEqual([ordinal(i, 1) for i in IDIOMAS], ["1ª", "1st", "1.ª", "1re"])


class Publicacao(unittest.TestCase):
    def test_versao_atual_esta_no_changelog(self):
        self.assertRegex(VERSAO, r"^\d+\.\d+\.\d+$")
        texto = Path(__file__).with_name("CHANGELOG.md").read_text(encoding="utf-8")
        self.assertEqual(re.search(r"^## \[(\d+\.\d+\.\d+)\]", texto, re.M).group(1), VERSAO)

    def test_cantos_do_overlay_tem_texto(self):
        for canto in CANTOS:
            self.assertIn(f"canto_{canto}", TEXTOS)
        self.assertIn(CONFIG_PADRAO["overlay_canto"], CANTOS)

    def test_idioma_do_windows_e_um_dos_disponiveis(self):
        self.assertIn(disp.idioma_do_windows(), IDIOMAS)


if __name__ == "__main__":
    unittest.main()
