import copy
import ctypes
import json
import math
import random
import re
import tempfile
import unittest
from pathlib import Path

import dispositivos as disp
import forca
import logitech
import volantes
from atualizacao import versao_nova
from compartilhar import REGRAS, exportar, importar, limpar_nome
from idiomas import IDIOMAS, TEXTOS, ordinal, traduzir
from mapeamento import (BOTOES_XBOX, CONFIG_PADRAO, CURVAS, EIXOS, MODELOS_CURVA, NEUTRO, RESPOSTA,
                        RESPOSTA_EMBREAGEM, RETA, Direcao, Leitura, Pad, calibrar_pedal, corrigir_giro,
                        direcao, direcional, giro, giro_necessario, interpolar, juntar, limites, marchas,
                        montar, pedal, posicao_alavanca, resposta)
from motor import Motor
from overlay import CANTOS, ITENS, TEMAS, Aparencia, Dados
from presets import CHAVES, Presets, ler_json, migrar
from versao import VERSAO


def eixos(**k):
    return {**dict.fromkeys(EIXOS, 65535), "x": 32767, **k}


def engatar(cfg, marcha):
    """Bits dos botões com a alavanca nessa marcha."""
    return 0 if marcha is None else 1 << cfg["posicoes"][marchas(cfg).index(marcha)]


def curvas(**pontos):
    """Todas desligadas, menos as que vierem aqui."""
    return {n: {"ligada": n in pontos, "pontos": list(pontos.get(n, RETA))} for n in CURVAS}


def respostas(**pedais):
    """Todos os pedais normais, menos o que vier aqui."""
    return {n: {**r, **pedais.get(n, {})} for n, r in CONFIG_PADRAO["resposta"].items()}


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


class DirecaoPersonalizada(unittest.TestCase):
    GRAU = 32767 / 450  # do sensor, com o volante em 900 graus

    def test_curva_reta_nao_muda_nada_e_qualquer_curva_nunca_desce(self):
        for t in (0, 0.01, 0.2, 0.37, 0.8, 0.999, 1):
            self.assertAlmostEqual(interpolar(RETA, t), t)
        sorte = random.Random(1)
        for _ in range(200):
            pontos = sorted(sorte.choice((0, 100, sorte.randint(0, 100))) for _ in RETA)
            s = [interpolar(pontos, t / 200) for t in range(201)]
            self.assertTrue(all(b >= a - 1e-12 for a, b in zip(s, s[1:])), pontos)
            self.assertTrue(0 <= min(s) and max(s) <= 1 + 1e-12, pontos)
            for p, entrada in zip(pontos, RETA):
                self.assertAlmostEqual(interpolar(pontos, entrada / 100), p / 100)

    def test_curva_da_direcao_substitui_a_suavidade(self):
        cfg = config(curva=2.5, zona_morta_jogo=0, graus_total=900,
                     curvas=curvas(direcao=(5, 10, 20, 50, 90)))
        self.assertAlmostEqual(direcao(32767 + 0.6 * 32767, cfg), 0.2, places=3)
        self.assertAlmostEqual(direcao(0, cfg), -0.9, places=3)

    def test_sensibilidade_de_cada_lado(self):
        cfg = config(zona_morta_jogo=0, graus_total=900, sens_esquerda=50, sens_direita=200)
        self.assertAlmostEqual(direcao(32767 + 100 * self.GRAU, cfg), 200 / 450, places=3)
        self.assertAlmostEqual(direcao(32767 - 100 * self.GRAU, cfg), -50 / 450, places=3)
        self.assertEqual(direcao(65535, cfg), 1)

    def test_centro_ajustado_e_area_neutra(self):
        cfg = config(zona_morta_jogo=0, centro_ajuste=10, centro_neutro=5)
        for graus, lado in ((10, 0), (14.9, 0), (5.1, 0), (17, 1), (3, -1)):
            valor = direcao(32767 + graus * self.GRAU, cfg)
            self.assertEqual((valor > 0) - (valor < 0), lado, graus)
        self.assertAlmostEqual(direcao(32767 + 190 * self.GRAU, cfg), 1, places=3)

    def test_filtro_desligado_nao_muda_nada(self):
        d, cfg = Direcao(), config()
        for i, valor in enumerate((32767, 40000, 100, 65535, 65534)):
            self.assertEqual(d.atualizar(valor, cfg, i / 200), valor)

    def test_suavizacao_chega_sem_passar(self):
        d, cfg = Direcao(), config(suavizacao=100)
        d.atualizar(30000, cfg, 0)
        s = [d.atualizar(40000, cfg, i / 200) for i in range(1, 400)]
        self.assertTrue(all(a <= b <= 40000 for a, b in zip(s, s[1:])))
        self.assertAlmostEqual(s[19], 30000 + 10000 * (1 - 0.3679), delta=20)  # 63% em 100 ms
        self.assertEqual(s[-1], 40000)
        d.reiniciar()  # depois de reconectar, vale a posição real na hora
        self.assertEqual(d.atualizar(50000, cfg, 9), 50000)

    def test_folga_devolve_os_graus_perdidos_sem_salto(self):
        d, cfg, folga = Direcao(), config(folga=4), 4 * self.GRAU
        aro = [i for i in range(0, 9000, 20)]
        aro += aro[::-1]
        sensor, preso = [], 0.0
        for a in aro:  # o sensor só anda quando o aro encosta em um dos lados da folga
            preso = max(a - folga / 2, min(a + folga / 2, preso))
            sensor.append(32767 + preso)
        saida = [d.atualizar(s, cfg, i / 200) for i, s in enumerate(sensor)]
        erro = lambda valores: sum(abs(v - 32767 - a) for v, a in zip(valores, aro)) / len(aro)
        self.assertLess(erro(saida), erro(sensor) / 3)
        self.assertLessEqual(max(abs(b - a) for a, b in zip(saida, saida[1:])), 41)


class PedaisECambio(unittest.TestCase):
    def test_curva_de_cada_pedal(self):
        cfg = config(curvas=curvas(acelerador=(0, 0, 0, 0, 100), freio=(50, 60, 70, 80, 100)))
        pad = montar(Leitura(eixos(z=32767, r=32767)), cfg)
        self.assertEqual(pad.rt, 0)
        self.assertAlmostEqual(pad.lt, 0.65 * 255, delta=2)

    def test_forca_do_pedal(self):
        cfg = config(resposta=respostas(freio={"forca": 150}, acelerador={"forca": 50}))
        saida = [round(100 * resposta(t / 100, "freio", cfg)) for t in (0, 20, 50, 67, 100)]
        self.assertEqual(saida, [0, 30, 75, 100, 100])
        self.assertEqual(resposta(1, "acelerador", cfg), 0.5)
        cfg["pedais"]["freio"] = {"eixo": "r", "solto": 0, "fundo": 1000}
        self.assertAlmostEqual(montar(Leitura(eixos(r=218)), cfg).lt / 255, 0.3, places=2)  # 3% de folga

    def test_comeco_piso_e_teto_do_pedal(self):
        cfg = config(resposta=respostas(freio={"comeco": 20, "minimo": 30, "maximo": 80}))
        saida = [round(100 * resposta(t / 100, "freio", cfg)) for t in (0, 20, 22, 60, 100)]
        self.assertEqual(saida, [0, 0, 31, 55, 80])

    def test_pedal_normal_nao_muda_nada_e_nenhum_ajuste_faz_ele_descer(self):
        cfg = config()
        for t in range(1001):
            self.assertEqual(resposta(t / 1000, "freio", cfg), t / 1000)
        for modelo in MODELOS_CURVA.values():
            self.assertTrue(REGRAS["curvas"](curvas(freio=modelo)))
        self.assertEqual(MODELOS_CURVA["sensivel"][0], 30)
        for _ in range(150):
            nome = random.choice(list(CONFIG_PADRAO["resposta"]))
            faixas = RESPOSTA_EMBREAGEM if nome == "embreagem" else RESPOSTA
            cfg["resposta"] = respostas(**{nome: {k: random.randint(*f) for k, f in faixas.items()}})
            cfg["curvas"] = curvas(**{nome: random.choice(list(MODELOS_CURVA.values()))})
            self.assertTrue(REGRAS["resposta"](cfg["resposta"]))
            s = [resposta(t / 500, nome, cfg) for t in range(501)]
            self.assertTrue(all(b >= a - 1e-12 for a, b in zip(s, s[1:])), cfg["resposta"][nome])
            self.assertEqual((s[0], max(s) <= 1), (0, True))
            if nome == "embreagem":
                self.assertGreater(s[-1], 0.5)  # sempre dá para trocar de marcha

    def test_embreagem_progressiva(self):
        cfg = config(cambio_manual=True, embreagem_progressiva=True)
        cfg["pedais"]["embreagem"] = {"eixo": "u", "solto": 65535, "fundo": 0}
        def acelerador(pisado):
            return montar(Leitura(eixos(z=0, u=round(65535 * (1 - pisado)))), cfg, "3").rt
        s = [acelerador(i / 50) for i in range(51)]
        self.assertEqual((s[0], s[10], s[40], s[50]), (255, 255, 0, 0))
        self.assertAlmostEqual(s[25], 128, delta=3)
        self.assertTrue(all(a >= b for a, b in zip(s, s[1:])))
        cfg["pedais"]["embreagem"] = None  # sem calibrar, não pode cortar o acelerador
        self.assertEqual(acelerador(0), 255)


class Protocolo(unittest.TestCase):
    def test_codigos_e_tamanhos_do_vigem(self):
        self.assertEqual([disp.PLUGAR, disp.DESPLUGAR, disp.VERSAO, disp.ESPERAR],
                         [0x2AA004, 0x2AA008, 0x2AA00C, 0x2AA010])
        self.assertEqual((disp.ENVIAR, disp.AVISO), (0x2AA808, 0x2AE804))
        tamanhos = [ctypes.sizeof(t) for t in (disp._Simples, disp._Plugar, disp._Enviar, disp._Aviso)]
        self.assertEqual(tamanhos, [8, 16, 20, 12])

    def test_estruturas_do_teclado_e_do_directinput(self):
        self.assertEqual(ctypes.sizeof(disp._Entrada), 40)
        self.assertEqual([ctypes.sizeof(t) for t in (forca._Aparelho, forca._Formato, forca._Objeto,
                                                     forca._Efeito)], [1100, 32, 24, 80])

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


class ComMotor(unittest.TestCase):
    """Preparação e atalhos dos testes que dirigem com o motor de verdade e aparelhos falsos."""

    def setUp(self):
        self.volante, self.virtual = FalsoVolante(), FalsoVirtual()
        self.teclas, self.fisicos, self.agora = set(), {}, 100.0
        self.digitadas = []
        self.m = Motor(config(), self.volante, lambda: self.virtual,
                       lambda i: self.fisicos.get(i), lambda t: t in self.teclas,
                       lambda: self.agora, lambda *k: self.digitadas.append(k))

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

    def _parar_no_neutro(self, segundos=5, **k):
        self._dirigir(None, **k)
        self.agora += segundos
        return self._dirigir(None, **k)


class Fluxo(ComMotor):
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


class Opcionais(ComMotor):
    """As opções que começam desligadas."""

    def _passar(self, segundos):
        for _ in range(round(segundos / 0.01)):
            self.agora += 0.01
            self.m.passo()

    def _toque(self, indice, **k):
        for botoes in (1 << indice, 0):
            self.volante.leitura = Leitura(eixos(z=0, **k), botoes)
            self.m.passo()
        return self.m.cambio.marcha

    def test_borboletas(self):
        self._ligar_cambio(embreagem=False)
        self.m.cfg.update(borboletas=True)
        subir, descer = self.m.cfg["borboletas_botoes"]
        self.volante.leitura = Leitura(eixos(), 1 << subir)
        self.m.passo()  # já estava apertada quando o câmbio foi ligado
        self.assertIsNone(self.m.cambio.marcha)
        self.volante.leitura = Leitura(eixos())
        self.m.passo()
        self.assertEqual([self._toque(subir) for _ in range(4)], ["1", "2", "3", "3"])
        self.assertEqual(self.m.cambio.recusou_em, self.agora)
        self.assertEqual([self._toque(descer) for _ in range(5)], ["2", "1", None, "R", "R"])
        self.assertEqual((self.m.saida.rt, self.m.saida.lt), (0, 255))
        self.volante.leitura = Leitura(eixos(), 1 << subir | 1)
        self.m.passo()
        self.assertEqual(self.m.saida.botoes, BOTOES_XBOX["A"])  # a borboleta não aperta mais o RB
        self.m.cfg["cambio_manual"] = False
        self.m.passo()
        self.assertEqual(self.m.saida.botoes, BOTOES_XBOX["A"] | BOTOES_XBOX["RB"])

    def test_borboletas_com_embreagem_e_com_o_volante_desligado(self):
        self._ligar_cambio(embreagem=True)
        self.m.cfg.update(borboletas=True)
        subir = self.m.cfg["borboletas_botoes"][0]
        self.volante.leitura = Leitura(eixos())
        self.m.passo()
        self.assertIsNone(self._toque(subir))
        self.assertEqual(self._toque(subir, u=0), "1")
        self.m.ligado = False
        self.assertEqual(self._toque(subir, u=0), "1")
        self.m.ligado = True
        self.assertEqual(self._toque(subir, u=0), "2")

    def test_tempo_de_troca(self):
        self._ligar_cambio(embreagem=False)
        self.m.cfg["tempo_troca"] = 0.3
        self._dirigir("1")
        self.agora += 1
        self.assertEqual(self._dirigir("1"), (51, 0))
        self._dirigir(None)
        self.assertEqual(self._dirigir("2"), (0, 0))
        self.assertEqual(self._dirigir("2", freio=True), (0, 255))  # o freio não espera
        self.agora += 0.29
        self.assertEqual(self._dirigir("2"), (0, 0))
        self.agora += 0.02
        self.assertEqual(self._dirigir("2"), (102, 0))

    def _pisar(self, acelerador=0.0, freio=0.0, segundos=0.5):
        self.volante.leitura = Leitura(eixos(z=round(65535 * (1 - acelerador)), r=round(65535 * (1 - freio))))
        self._passar(segundos)
        return self.m.ligado

    def test_ligar_sozinho(self):
        self.assertFalse(self._pisar(1))  # a opção começa desligada
        self.m.cfg["auto_ligar"] = True
        self._pisar(0)
        self.assertFalse(self._pisar(0.2))
        self.assertFalse(self._pisar(1, segundos=0.05))  # esbarrão
        self._pisar(0)
        self.assertTrue(self._pisar(1))
        self.teclas = {"W"}
        self.assertTrue(self._pisar(0.5))  # digitando com o pé no pedal: segue ligado
        self.assertFalse(self._pisar(0))
        self.assertFalse(self._pisar(1))   # andando a pé, pisar sem querer não liga
        self.teclas = set()
        self._pisar(0)
        self.assertTrue(self._pisar(freio=1))

    def test_desligar_com_o_pe_no_pedal_nao_religa_na_hora(self):
        self.m.cfg["auto_ligar"] = True
        self._pisar(0)
        self.assertTrue(self._pisar(1))
        self.teclas = {"F7"}
        self.m.passo()
        self.assertFalse(self._pisar(1))
        self._pisar(0)
        self.assertTrue(self._pisar(1))

    def test_analogico_do_controle_tambem_desliga(self):
        self.m.cfg.update(auto_ligar=True, juntar_controle=False)
        self.m.ligado = True
        self.fisicos = {1: Pad(ly=30000)}
        self.m.passo()
        self.m.procurar_controles()
        self.assertFalse(self._pisar(0))
        self.assertEqual(self.m.saida, NEUTRO)  # lido só para isso: não vai para o jogo

    def test_piloto_automatico(self):
        self.m.ligado = True
        self.m.cfg.update(piloto=True, tecla_piloto="F9", botao_piloto=20)

        def apertar():
            self.teclas = {"F9"}
            self.m.passo()
            self.teclas = set()
            self.m.passo()
        apertar()
        self.assertIsNone(self.m.piloto)  # sem acelerar não há o que segurar
        self._pisar(0.6)
        segurando = self.m.saida.rt
        self.volante.leitura = Leitura(self.volante.leitura.eixos, 1 << 20)
        self.m.passo()
        self._pisar(0)
        self.assertEqual(self.m.saida.rt, segurando)
        self._pisar(1)
        self.assertEqual(self.m.saida.rt, 255)  # pisar mais vale mais
        self._pisar(freio=0.3)
        self.assertEqual((self.m.piloto, self.m.saida.rt), (None, 0))
        for soltar in (apertar, lambda: setattr(self.m, "ligado", False),
                       lambda: self.m.cfg.update(piloto=False),
                       lambda: setattr(self.volante, "leitura", None)):
            self.m.ligado = self.m.cfg["piloto"] = True
            self._pisar(0.6)
            apertar()
            self._pisar(0)
            self.assertEqual(self.m.saida.rt, segurando)
            soltar()
            self.m.passo()
            self.assertEqual((self.m.piloto, self.m.saida.rt), (None, 0))

    def test_piloto_com_cambio_segue_a_marcha_e_solta_no_ponto_morto(self):
        self._ligar_cambio(embreagem=False)
        self.m.cfg.update(piloto=True, tecla_piloto="F9")
        self._dirigir("1")
        self.teclas = {"F9"}
        self.assertEqual(self._dirigir("1"), (51, 0))
        self.assertEqual(self._dirigir("1", acelerador=False), (51, 0))
        self._dirigir(None, acelerador=False)
        self.assertEqual(self._dirigir("2", acelerador=False), (102, 0))
        self._parar_no_neutro(acelerador=False)
        self._dirigir(None, acelerador=False)
        self.assertEqual(self._dirigir("1", acelerador=False), (0, 0))

    def test_teclas_do_teclado(self):
        cfg = self.m.cfg
        cfg.update(teclas=[[20, "H"], [21, "H"], [22, "Space"], [23, ""], [None, "E"], [4, "Q"]])
        def aperta(*indices):
            self.digitadas.clear()
            self.volante.leitura = Leitura(eixos(), sum(1 << i for i in indices))
            self.m.passo()
            return sorted(self.digitadas)
        self.m.ligado = True
        self.assertEqual(aperta(20), [])  # a opção começa desligada
        cfg["teclado"] = True
        self.assertEqual(aperta(20), [("H", True)])
        self.assertEqual(aperta(20, 21), [])  # dois botões na mesma tecla: aperta uma vez só
        self.assertEqual(aperta(21, 22, 23), [("Space", True)])
        self.m.ligado = False  # desligar com o botão apertado não pode deixar a tecla presa
        self.assertEqual(aperta(21, 22), [("H", False), ("Space", False)])
        self.m.ligado = True
        aperta(20)
        self.digitadas.clear()
        self.volante.leitura = None
        self.m.passo()
        self.assertEqual(self.digitadas, [("H", False)])
        cfg.update(cambio_manual=True, borboletas=True)
        self.assertEqual(aperta(4), [])  # é uma borboleta

    def test_tecla_apertada_pelo_volante_nao_desliga_sozinho(self):
        self.m.cfg.update(auto_ligar=True, teclado=True, teclas=[[20, "W"]])
        self.m.ligado = True
        self.m._teclar = lambda t, apertar: (self.teclas.add if apertar else self.teclas.discard)(t)
        self.volante.leitura = Leitura(eixos(), 1 << 20)
        self._passar(1)
        self.assertEqual((self.m.ligado, self.teclas), (True, {"W"}))


class ForcaFalsa:
    recusa = ()

    def __init__(self, registro, erro=None):
        self.registro = registro
        if erro:
            raise erro

    def aplicar(self, nome, dados):
        if nome in self.recusa:
            raise forca.SemForca
        self.registro.append((nome, dados.forca if nome == "vibracao" else dados.direita
                              if nome in ("peso", "atrito") else dados.limite_direita))

    def parar(self, nome):
        self.registro.append(("parar", nome))

    def fechar(self):
        self.registro.append(("fechar",))


class MolaDaVolta(unittest.TestCase):
    """A mola que é leve na ida e forte na volta, com um volante simulado."""
    PASSO = 0.007

    def _guiar(self, graus, segundos, limiar=3):
        """Mão levando o volante por graus(t) -> [(graus, quanto)]."""
        volta = forca.Volta()
        return [(graus(t), volta.atualizar(graus(t), t, limiar))
                for t in (i * self.PASSO for i in range(1, round(segundos / self.PASSO)))]

    def _soltar(self, de, atrito=0.08, segundos=4, **ajustes):
        """Solta o volante parado em "de" graus -> (segundos até o centro, quanto passou, onde parou)."""
        cfg, volta = config(**ajustes), forca.Volta()
        graus, velocidade, fim, passou, h = de, 0.0, 0, 0.0, 0.001
        for i in range(round(segundos / h)):
            if i % 7 == 0:
                quanto = volta.atualizar(graus, (i + 1) * h, cfg["mola_volta_graus"])
                mola = forca.mola(cfg, None, quanto)
            torque = -math.copysign(min(mola.limite_direita, mola.direita * abs(graus) / 150), graus) * 2.2e-4
            segura = math.copysign(atrito, velocidade or torque)
            if velocidade or abs(torque) > atrito:
                nova = velocidade + math.degrees((torque - segura - 0.1 * math.radians(velocidade)) / 0.035) * h
                velocidade = 0.0 if velocidade * nova < 0 else nova
            graus += velocidade * h
            passou = max(passou, -graus)
            fim = i * h if abs(graus) > 10 else fim
        return fim, passou, graus

    def test_volta_como_a_mola_forte_e_puxa_como_a_fraca(self):
        for de in (45, 90, 200):
            fraca, forte = self._soltar(de, mola=10), self._soltar(de, mola=70)
            muda = self._soltar(de, mola=10, mola_volta=70)
            self.assertLess(muda[0], forte[0] + 0.45)  # o tempo de perceber que soltou
            self.assertLess(muda[0], fraca[0] * 0.75)
            self.assertLessEqual(muda[1], forte[1] + 1)  # não passa mais do centro por causa disso
        self.assertTrue(all(q == 0 for _, q in self._guiar(lambda t: min(90, 120 * t), 3)))

    def test_mao_tremendo_ou_cedendo_devagar_nao_e_soltar(self):
        self.assertTrue(all(q == 0 for _, q in self._guiar(lambda t: 60 + math.sin(25 * t), 3)))
        self.assertTrue(all(q == 0 for _, q in self._guiar(lambda t: 90 - 4 * t, 5)))
        treme = lambda t: 60 + 3 * math.sin(25 * t)
        self.assertTrue(any(q for _, q in self._guiar(treme, 3)))
        self.assertTrue(all(q == 0 for _, q in self._guiar(treme, 3, limiar=8)))

    def test_segurar_ou_puxar_de_novo_deixa_a_mola_leve(self):
        segura = self._guiar(lambda t: max(50, 90 - 200 * t), 1)
        self.assertEqual((max(q for _, q in segura), segura[-1][1]), (1, 0))
        puxa = self._guiar(lambda t: 50 + 200 * abs(t - 0.2), 0.4)
        self.assertEqual((max(q for _, q in puxa), puxa[-1][1]), (1, 0))

    def test_limiar_grande_espera_a_volta_e_nao_atrasa_a_mola_leve(self):
        for limiar in (15, 30, 60):
            for rapidez in (60, 150, 300):
                solta = self._guiar(lambda t: max(0, 200 - rapidez * t), 200 / rapidez, limiar)
                voltou = next(200 - graus for graus, quanto in solta if quanto)
                self.assertGreaterEqual(voltou, limiar)
                self.assertLess(voltou, limiar * 1.6)
            puxa = self._guiar(lambda t: 200 - 250 * t if t < 0.5 else 75 + 150 * (t - 0.5), 1, limiar)
            self.assertEqual(max(q for _, q in puxa), 1)
            self.assertLess(next(g for g, q in puxa[75:] if not q), 105)
        self.assertTrue(all(q == 0 for _, q in self._guiar(lambda t: max(0, 45 - 250 * t), 1, limiar=60)))

    def test_curva_para_o_outro_lado_vai_ficando_leve(self):
        ultimo = {}
        for graus, quanto in self._guiar(lambda t: 90 - 150 * t, 1.4):
            ultimo[round(graus / 10) * 10] = quanto
        self.assertEqual((ultimo[30], ultimo[-10], ultimo[-100]), (1, 1, 0))
        # Mais rápido do que veio, só pode ser a mão.
        empurra = self._guiar(lambda t: 60 - 100 * t if t < 0.6 else -300 * (t - 0.6), 0.75)
        self.assertEqual((empurra[80][1], empurra[-1][1]), (1, 0))

    def test_volante_balancando_sozinho_continua_com_a_mola_forte(self):
        balanco = self._guiar(lambda t: 80 * math.cos(9 * t), 3)
        self.assertGreater(min(q for _, q in balanco[-150:]), 0.5)
        self.assertLess(self._soltar(120, atrito=0.02, segundos=8, mola=10, mola_volta=70)[2], 15)

    def test_relogio_parado_ou_volante_sumido_nao_atrapalha(self):
        volta = forca.Volta()
        for instante in (1, 1, 0.5, 60):
            self.assertEqual(volta.atualizar(80, instante, 3), 0)


class ForcaNoVolante(unittest.TestCase):
    def setUp(self):
        self.agora, self.erro, self.registro = 100.0, None, []
        self.virtual = FalsoVirtual()
        self.virtual.motores, self.virtual.ouvir_vibracao = (0, 0), lambda: None
        volante = FalsoVolante()
        volante.aparelho, volante.leitura = volantes.G920, Leitura(eixos())
        self.m = Motor(config(), volante, lambda: self.virtual, lambda i: None, lambda t: False)
        self.m.ligado = True
        self.m.passo()
        self.f = forca.Forca(self.m, 0, lambda aparelho, janela: ForcaFalsa(self.registro, self.erro),
                             lambda: self.agora)

    def _passo(self):
        self.registro.clear()
        self.f.passo()
        return self.registro

    def test_so_abre_o_volante_quando_precisa(self):
        self.assertEqual((self._passo(), self.f.estado), ([], ""))
        self.m.cfg["vibracao"], self.m.ligado = 50, False
        self.assertEqual(self._passo(), [])
        self.m.ligado = True
        self.assertEqual((self._passo(), self.f.estado), ([("vibracao", 0)], "forca_ok"))
        self.assertEqual(self._passo(), [])  # nada mudou
        self.virtual.motores = 255, 0
        self.assertEqual(self._passo(), [("vibracao", 5000)])
        self.m.cfg["mola"] = 30
        self.assertEqual(self._passo(), [("mola", 3000)])
        self.m.cfg["vibracao"] = 0
        self.assertEqual(self._passo(), [("parar", "vibracao")])
        self.m.ligado = False
        self.assertEqual(self._passo(), [("fechar",)])

    def test_erros_nao_derrubam_e_tenta_de_novo(self):
        self.m.cfg["vibracao"] = 100
        for self.erro, estado in ((OSError(5, "ocupado"), "forca_ocupado"), (forca.SemForca(), "forca_sem")):
            self.agora += 10
            self._passo()
            self.assertEqual(self.f.estado, estado)
            self.assertIn(estado, TEXTOS)
        self.erro = None
        self._passo()
        self.assertEqual(self.f.estado, "forca_sem")  # ainda não deu o tempo de tentar de novo
        self.agora += 10
        self._passo()
        self.assertEqual(self.f.estado, "forca_ok")

    def test_efeito_recusado_nao_desliga_os_outros(self):
        self.addCleanup(setattr, ForcaFalsa, "recusa", ())
        ForcaFalsa.recusa = ("peso",)
        self.m.cfg.update(peso=40, atrito=20)
        self.assertEqual((self._passo(), self.f.estado), ([("atrito", 2000)], "forca_ok"))
        self.assertEqual((self._passo(), self.f.recusados), ([], ("peso",)))
        self.m.cfg["atrito"] = 0  # sobrou só o recusado
        self._passo()
        self.assertEqual((self.registro[-1], self.f.estado), (("fechar",), "forca_sem"))

    def test_forca_geral_diminui_todas(self):
        self.m.cfg.update(mola=50, peso=40, atrito=20, vibracao=100, forca_geral=50)
        self.virtual.motores = 255, 0
        self.assertEqual(dict(self._passo()), dict(mola=2500, peso=2000, atrito=1000, vibracao=5000))
        self.m.cfg["forca_geral"] = 0
        self.assertEqual((self._passo(), self.f.estado), ([("fechar",)], ""))

    def test_forcas_com_o_volante_desligado(self):
        self.virtual.motores, self.m.ligado = (255, 0), False
        self.m.cfg.update(mola=50, vibracao=100)
        self.assertEqual(self._passo(), [])
        self.m.cfg["forca_sempre"] = True
        self.assertEqual(self._passo(), [("mola", 5000)])  # a pé, a vibração não passa
        self.m.leitura = None
        self.assertEqual(self._passo(), [("fechar",)])

    def test_teste_funciona_sem_jogo_e_acaba_sozinho(self):
        self.m.ligado = False
        self.m.cfg.update(mola=50, vibracao=40)
        self.f.testar()
        self.assertEqual(self._passo(), [("mola", 5000), ("vibracao", 4000)])
        self.agora += 2
        self.assertEqual(self._passo(), [("vibracao", 0)])
        self.agora += 9
        self.assertEqual(self._passo(), [("fechar",)])
        self.m.leitura = None  # ninguém mexeu no volante ainda
        self.f.testar()
        self.assertEqual(self._passo(), [("mola", 5000), ("vibracao", 4000)])
        self.m.volante.conectado = False
        self.assertEqual(self._passo(), [("fechar",)])

    def test_mola_fica_forte_so_enquanto_o_volante_volta(self):
        def forcas(graus, vezes=30):
            registro = []
            for _ in range(vezes):
                self.agora += 0.007
                self._x = max(graus, self._x - 4) if graus < self._x else min(graus, self._x + 4)
                self.m.leitura = Leitura(eixos(x=round(32767 + self._x * 32767 / 450)))
                registro += [v for _, v in self._passo()]
            return registro

        self._x = 0
        self.m.cfg.update(mola=10, mola_volta=60)
        self.assertEqual(forcas(100), [1000])
        self.assertEqual(forcas(40, 15), [2000, 3000, 4000, 5000, 6000])
        self.assertEqual(forcas(40, 60)[-1], 1000)  # a mão segurou
        self.m.cfg.update(mola=70)  # a da volta só vale se for maior
        self.assertEqual((forcas(100), forcas(40)), ([7000], []))
        self.m.cfg.update(mola=0, mola_volta=50, forca_geral=50)
        self.assertEqual(forcas(100)[-1], 0)
        self.assertEqual(max(forcas(40, 15)), 2500)

    def test_firmeza_e_giro_real_da_mola(self):
        volta = [forca.mola(config(mola=10, mola_volta=60, mola_firmeza=f), None, 1) for f in (0, 80)]
        self.assertEqual([(m.direita, m.limite_direita) for m in volta], [(10000, 6000), (8000, 6000)])
        mola = forca.mola(config(mola=30))
        self.assertEqual((mola.direita, mola.limite_direita), (6000, 3000))
        mola = forca.mola(config(mola=30, mola_firmeza=100, forca_geral=50, centro_ajuste=18), 360)
        self.assertEqual((mola.direita, mola.limite_direita, mola.centro), (5000, 1500, 1000))

    def test_mola_segue_o_centro_escolhido(self):
        cfg = config(mola=50, centro=32767 + 3277, centro_ajuste=-45, centro_neutro=4.5)
        mola = forca.mola(cfg)
        self.assertEqual((mola.centro, mola.limite_direita, mola.folga), (0, 5000, 100))
        self.assertEqual(forca.onda((0, 255), 100).forca, 6000)


class CanalFalso:
    def __init__(self, giro=900):
        self.giro, self.registro, self.falhar = giro, [], False

    def ler(self):
        if self.falhar:
            raise OSError
        return self.giro

    def definir(self, graus):
        self.ler()
        self.giro = graus
        self.registro.append(graus)

    def fechar(self):
        self.registro.append("fechou")


class GiroPeloApp(unittest.TestCase):
    def setUp(self):
        self.agora, self.canal = 100.0, CanalFalso()
        self.volante = FalsoVolante()
        self.volante.aparelho, self.volante.leitura = volantes.G920, Leitura(eixos())
        self.m = Motor(config(giro_pelo_app=True), self.volante, FalsoVirtual, lambda i: None, lambda t: False)
        self.g = logitech.Giro(self.m, lambda _aparelho: self.canal, lambda: self.agora)

    def _passar(self, vezes=3):
        for _ in range(vezes):
            self.g.passo()
            self.agora += 0.3

    def test_segue_a_regua_confere_e_devolve(self):
        self.g.passo()
        self.assertEqual(self.canal.registro, [])  # a régua ainda pode estar andando
        self._passar()
        self.assertEqual((self.canal.registro, self.m.giro_real, self.g.estado), ([360], 360, "giro_ok"))
        self.canal.giro = 900  # outro programa mudou
        self._passar(8)
        self.assertEqual(self.canal.registro, [360, 360])
        self.m.cfg.update(graus_total=600, centro=32730)  # meio grau fora do zero
        self._passar()
        self.assertEqual(self.canal.registro[-1], 600)
        self.m.cfg["graus_total"] = 90  # menos do que o volante aceita
        self._passar()
        self.assertEqual((self.canal.registro[-1], self.g.estado), (180, "giro_ok"))
        self.m.cfg["giro_pelo_app"] = False
        self._passar()
        self.assertEqual((self.canal.registro[-2:], self.m.giro_real, self.g.estado), ([900, "fechou"], None, ""))

    def test_sem_a_opcao_ou_em_outro_volante_nem_abre(self):
        self.m.cfg["giro_pelo_app"] = False
        self._passar()
        self.m.cfg["giro_pelo_app"], self.volante.aparelho = True, "046D:C24F"
        self._passar()
        self.assertEqual((self.canal.registro, self.m.giro_real), ([], None))

    def test_volante_que_nao_responde_e_cabo_solto(self):
        self.canal.falhar = True
        self._passar()
        self.assertEqual((self.g.estado, self.m.giro_real), ("giro_sem", None))
        self.canal.falhar = False
        self._passar(8)
        self.assertEqual((self.g.estado, self.m.giro_real), ("giro_ok", 360))
        self.volante.conectado = False
        self._passar(1)
        self.assertEqual((self.g.estado, self.m.giro_real), ("", None))

    def test_angulo_continua_certo_com_qualquer_giro(self):
        cfg = config(centro=32767 + 1000)
        for graus in (-170, -45, 0, 90, 179):
            certo = giro(32767 + graus / 450 * 32767, cfg)
            menor = corrigir_giro(Leitura(eixos(x=32767 + graus / 180 * 32767)), 360, cfg)
            self.assertAlmostEqual(giro(menor.eixos["x"], cfg), certo, places=6)
        leitura = Leitura(eixos())
        self.assertIs(corrigir_giro(leitura, None, cfg), leitura)
        self.volante.leitura, self.m.giro_real = Leitura(eixos(x=65535)), 360
        self.m.passo()
        self.assertEqual(round(giro(self.m.leitura.eixos["x"], self.m.cfg)), 180)

    def test_giro_necessario_alcanca_os_dois_lados(self):
        self.assertEqual(giro_necessario(config()), 360)
        for opcoes in (dict(centro_ajuste=12), dict(sens_esquerda=50), dict(sens_direita=200, sens_esquerda=200),
                       dict(centro=32767 - 900, centro_neutro=5, sens_direita=80)):
            cfg = config(**opcoes)
            fim = giro_necessario(cfg) / 2 / 450 * 32767
            lados = [abs(direcao(32767 + v, cfg)) for v in (fim, -fim)]
            self.assertAlmostEqual(min(lados), 1, places=2, msg=opcoes)
            antes = [abs(direcao(32767 + v * 0.98, cfg)) for v in (fim, -fim)]
            self.assertLess(min(antes), 1, opcoes)

    def test_conversa_com_o_volante(self):
        class Volante(logitech.CanalLogitech):
            """Responde como o G920: o recurso de força é o 11 e cada pedido volta com os mesmos números."""
            graus, fila, recusar = 900, (), False

            def _transferir(self, funcao, dados, segundos):
                if funcao is disp.kernel32.WriteFile:
                    self.pedido = bytes(dados)
                    relatorio, aparelho, recurso, chamada, *dados = self.pedido
                    if recurso == 0:
                        dados = [11 if dados[:2] == [0x81, 0x23] else 0]
                    elif chamada >> 4 == 6:
                        self.graus = dados[0] << 8 | dados[1]
                    elif chamada >> 4 == 5:
                        dados = list(self.graus.to_bytes(2, "big"))
                    certa = [relatorio, aparelho, recurso, chamada, *dados]
                    if self.recusar:
                        certa = [relatorio, aparelho, 0xFF, recurso, chamada, 2]
                    self.fila = [[relatorio, aparelho, 3, 0x51, 9, 9], certa]  # a primeira é do G HUB
                    return True
                if not self.fila:
                    return False
                resposta = self.fila.pop(0)
                dados[:len(resposta)] = resposta
                return True

        antes = logitech._canais
        self.addCleanup(setattr, logitech, "_canais", antes)
        logitech._canais = lambda _aparelho: [("NUL", 64, 64)]
        canal = Volante(volantes.G920)
        self.addCleanup(canal.fechar)
        self.assertEqual((canal.ler(), canal.pedido[:4].hex()), (900, "12ff0b5b"))
        canal.definir(540)
        self.assertEqual((canal.pedido[:6].hex(), canal.ler()), ("12ff0b6b021c", 540))
        canal.recusar = True
        self.assertRaises(logitech.SemGiro, canal.ler)
        logitech._canais = lambda _aparelho: []
        self.assertRaises(logitech.SemGiro, Volante, volantes.G920)


class VersaoNova(unittest.TestCase):
    def test_so_avisa_se_for_mais_nova(self):
        for publicada, atual, esperado in (("v1.10.0", "1.9.0", "1.10.0"), ("v1.2.0", "1.2.0", ""),
                                           ("v1.2.0", "1.3.0", ""), ("2.0.0", "1.9.9", "2.0.0")):
            resposta = json.dumps({"tag_name": publicada}).encode()
            self.assertEqual(versao_nova(lambda _url: resposta, atual), esperado)

    def test_sem_internet_ou_resposta_estranha_fica_quieto(self):
        def sem_rede(_url):
            raise OSError
        self.assertEqual(versao_nova(sem_rede), "")
        for resposta in (b"", b"[]", b"{}", b"\xff", b'{"tag_name": 3}', b'{"tag_name": "nova"}'):
            self.assertEqual(versao_nova(lambda _url: resposta), "", resposta)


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

    def test_preset_da_versao_anterior_desliga_o_que_nao_existia(self):
        p = Presets(self.arquivo)
        p.salvar("a", config())
        novas = ("curvas", "auto_ligar", "borboletas", "teclas", "mola", "sens_direita")
        for chave in novas:
            del p._dados["a"][chave]
        cfg = config(auto_ligar=True, borboletas=True, mola=50, folga=3, overlay_itens=["freio"],
                     borboletas_botoes=[7, 8])
        p.aplicar("a", cfg)
        self.assertEqual([cfg[k] for k in novas], [CONFIG_PADRAO[k] for k in novas])
        self.assertIsNot(cfg["curvas"], CONFIG_PADRAO["curvas"])
        # São do volante e da tela, e não do jogo
        self.assertEqual((cfg["folga"], cfg["overlay_itens"], cfg["borboletas_botoes"]), (3, ["freio"], [7, 8]))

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

    def test_volante_guardado_por_versao_antiga_ganha_as_opcoes_novas(self):
        antigo = {k: copy.deepcopy(CONFIG_PADRAO[k]) for k in ("centro", "pedais", "posicoes", "botoes",
                                                               "botao_alternar", "botao_cambio", "graus_ghub")}
        cfg = config(aparelho=volantes.G920, folga=5, aparelhos={"046D:C24F": {**antigo, "centro": 30000}})
        self.assertFalse(volantes.trocar_aparelho(cfg, "046D:C24F"))
        self.assertEqual((cfg["centro"], cfg["folga"], cfg["borboletas_botoes"]), (30000, 0, [4, 5]))
        volantes.trocar_aparelho(cfg, "1234:5678")
        self.assertEqual(cfg["borboletas_botoes"], [None, None])
        volantes.trocar_aparelho(cfg, volantes.G920)
        self.assertEqual(cfg["folga"], 5)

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
                     cambio_manual=[1, "sim"], botao_alternar=[-1, 32, "3", True],
                     curvas=[{}, None, {**curvas(), "freio": {"ligada": True, "pontos": [50, 40, 60, 80, 100]}},
                             {**curvas(), "freio": {"ligada": 1, "pontos": list(RETA)}},
                             {**curvas(), "freio": {"ligada": True, "pontos": [0, 100]}}],
                     teclas=[[], [[None, ""]] * 7, [[1, "Win"]] * 6, [[1]] * 6, [[99, "A"]] * 6],
                     resposta=[{}, None, respostas(freio={"forca": 0}), respostas(freio={"outra": 1}),
                               respostas(embreagem={"forca": 50}), respostas(embreagem={"maximo": 10}),
                               respostas(freio={"minimo": None})],
                     forca_geral=[-5], peso=[101], atrito=["1"], mola_firmeza=[200], forca_sempre=[1],
                     mola=[-1, 101], mola_volta=[-5, 101], mola_volta_graus=[0, 61, "3"], vibracao=[1000], freio_de_mao=["", "ZZ", None], tempo_troca=[9],
                     sens_esquerda=[0], centro_neutro=[45], suavizacao=[-5, 1e9], tecla_piloto=["W"])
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

    def test_atalho_repetido_fica_so_com_o_primeiro(self):
        _nome, preset = self._com(tecla_alternar="F8", tecla_cambio="F9", tecla_piloto="F9")
        self.assertEqual([preset[k] for k in ("tecla_alternar", "tecla_cambio", "tecla_piloto")],
                         ["F8", "F9", ""])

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
        app, abas = (Path(__file__).with_name(n).read_text(encoding="utf-8") for n in ("app.py", "abas.py"))
        usadas = set(re.findall(r'self\.t\("(\w+)"', app + abas))
        usadas |= set(re.findall(r'_estado\(self\.\w+, "(\w+)"', app))
        usadas |= set(re.findall(r'_(?:opcao|dica|titulo|ajuste)\((?:f|linha), "(\w+)"', abas))
        usadas |= {f"{c}_dica" for c, resto in re.findall(r'_ajuste\(f, "(\w+)"(.*)', abas)
                   if "dica=False" not in resto}
        usadas |= {c for par in re.findall(r'_atalho\(f, "(\w+)", "(\w+)"', abas) for c in par}
        usadas |= {f"overlay_{c}" for c in Aparencia._fields if c != "itens"}
        usadas |= {f"pedal_{campo}{x}" for campo in RESPOSTA for x in ("", "_dica")}
        usadas |= {f"modelo_{m}" for m in (*MODELOS_CURVA, "minha")} | {*forca.FORCAS, "em_auto", "em_zero"}
        usadas |= {"forca_ok", "forca_sem", "forca_ocupado", "giro_ok", "giro_sem"}
        usadas |= {f"item_{i}" for i in ITENS} | {f"tema_{x}" for x in TEMAS} | set(CURVAS)
        self.assertGreater(len(usadas), 120)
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

    def test_overlay_comeca_so_com_a_marcha_como_antes(self):
        campos = {k: CONFIG_PADRAO[f"overlay_{k}"] for k in Aparencia._fields}
        self.assertEqual(Aparencia(**{**campos, "itens": tuple(campos["itens"])}), Aparencia())
        for item in set(ITENS) - {"volante", "angulo"}:
            self.assertIn(item, Dados._fields)

    def test_tudo_que_e_novo_comeca_desligado(self):
        for chave in ("auto_ligar", "borboletas", "piloto", "teclado", "embreagem_progressiva", "vibracao",
                      "mola", "mola_volta", "peso", "atrito", "forca_sempre", "giro_pelo_app", "suavizacao",
                      "folga", "centro_ajuste", "centro_neutro", "tempo_troca"):
            self.assertFalse(CONFIG_PADRAO[chave], chave)
        self.assertFalse(any(c["ligada"] for c in CONFIG_PADRAO["curvas"].values()))
        self.assertEqual(CONFIG_PADRAO["forca_geral"], 100)

    def test_idioma_do_windows_e_um_dos_disponiveis(self):
        self.assertIn(disp.idioma_do_windows(), IDIOMAS)


if __name__ == "__main__":
    unittest.main()
