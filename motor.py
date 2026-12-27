"""Laço que lê o volante ~200 vezes por segundo e atualiza o controle virtual."""
import threading
import time

import dispositivos as disp
from mapeamento import (NEUTRO, Cambio, Direcao, corrigir_giro, efeito, embreagem_pisada, juntar, montar,
                        pressao, teclas, usa_borboletas)

ATALHOS = ("tecla_alternar", "tecla_cambio", "tecla_piloto")


class Motor:
    def __init__(self, cfg, volante=None, criar_virtual=disp.ControleVirtual,
                 ler_controle=disp.ler_xinput, tecla=disp.tecla_apertada,
                 relogio=time.monotonic, teclar=disp.teclar):
        self.cfg = cfg
        self.volante = volante or disp.Volante(cfg)
        self._criar_virtual = criar_virtual
        self._ler_controle = ler_controle
        self._tecla = tecla
        self._relogio = relogio
        self._teclar = teclar
        self.virtual = None
        self.controles = []        # posições XInput dos controles físicos
        self.erro = ""
        self.sem_driver = False    # o ViGEmBus falta ou não responde
        self.driver_parado = False  # está instalado, mas não responde
        self.ligado = False        # modo volante
        self.leitura = None
        self.giro_real = None      # giro do volante, quando é o app que o ajusta (logitech.py)
        self.cambio = Cambio()
        self.direcao = Direcao()
        self.piloto = None         # acelerador (0 a 1) que o piloto automático está segurando
        self.latencia = 0.0        # ms entre começar a ler o volante e entregar ao driver
        self.saida = NEUTRO
        self.amostras = None       # lista durante a calibração
        self.pausado = False       # True enquanto a tela aprende um botão
        self._enviado = None
        self._teclas_antes = set()
        self._botoes_antes = 0
        self._seguras = set()      # teclas do teclado que o volante está apertando
        self._mudar_desde = None   # desde quando há motivo para ligar ou desligar sozinho
        self._soltou = True        # os pedais foram soltos depois que o modo volante desligou
        self._proxima_tentativa = 0.0
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._laco, daemon=True)

    def iniciar(self):
        self._thread.start()

    def encerrar(self):
        self._parar.set()
        self._thread.join(timeout=3)
        self._apertar_teclas(set())
        if self.virtual:
            self.virtual.fechar()
            self.virtual = None

    def _laco(self):
        while not self._parar.is_set():
            try:
                self.passo()
            except Exception as e:  # mantém o laço vivo e mostra o problema na tela
                self.erro = f"{type(e).__name__}: {e}"
                time.sleep(0.5)
            time.sleep(0.004)

    @property
    def indice_virtual(self):
        virtual = self.virtual  # a outra thread pode trocar este valor
        return virtual.indice if virtual else None

    def procurar_controles(self):
        """Consultar posição vazia do XInput é lento, então a tela chama isto a cada segundo."""
        indice = self.indice_virtual
        # Sem saber qual posição é a do virtual, ler as outras poderia realimentar a saída.
        self.controles = [] if indice is None else [
            i for i in range(4) if i != indice and self._ler_controle(i) is not None]

    def _garantir_virtual(self):
        if self.virtual or time.monotonic() < self._proxima_tentativa:
            return
        self._proxima_tentativa = time.monotonic() + 3
        try:
            self.controles = []  # as posições podem ter mudado
            self.virtual = self._criar_virtual()
        except disp.SemDriver:
            self.sem_driver, self.driver_parado = True, disp.driver_instalado()
        except OSError as e:
            self.sem_driver, self.erro = False, str(e)
        else:
            self.sem_driver, self.erro = False, ""
            self._enviado = None

    def _checar_atalhos(self):
        """Só vale o instante em que a tecla ou o botão é apertado, não enquanto fica seguro."""
        apertadas = {t for t in map(self.cfg.get, ATALHOS) if t and self._tecla(t)}
        botoes = self.leitura.botoes if self.leitura else 0
        teclas_novas, botoes_novos = apertadas - self._teclas_antes, botoes & ~self._botoes_antes
        self._teclas_antes, self._botoes_antes = apertadas, botoes
        if self.pausado:
            return

        def apertou(tecla, botao):
            indice = self.cfg[botao]
            return self.cfg[tecla] in teclas_novas \
                or indice is not None and botoes_novos >> indice & 1

        if apertou("tecla_alternar", "botao_alternar"):
            self.ligado = not self.ligado
        if apertou("tecla_cambio", "botao_cambio"):
            self.cfg["cambio_manual"] = not self.cfg["cambio_manual"]
        if self.cfg["piloto"] and self.dirigindo and apertou("tecla_piloto", "botao_piloto"):
            pisado = efeito(self.leitura, "acelerador", self.cfg)
            self.piloto = pisado if self.piloto is None and pisado > 0.05 else None

    @property
    def dirigindo(self):
        """O volante está mandando no jogo agora?"""
        return self.ligado and self.leitura is not None and self.amostras is None and not self.pausado

    def _ligar_sozinho(self, fisicos):
        """O pedal liga o modo volante. O WASD ou o analógico, com os pedais soltos, desliga."""
        if not self.cfg["auto_ligar"] or not self.leitura or self.amostras is not None or self.pausado:
            self._mudar_desde = None
            return
        pisado = max(pressao(self.leitura, p, self.cfg) for p in ("acelerador", "freio"))
        andando = any(self._tecla(t) for t in "WASD" if t not in self._seguras) \
            or any(max(abs(f.lx), abs(f.ly)) > 16000 for f in fisicos)
        if self.ligado:
            self._soltou = False
            mudar, espera = andando and pisado < 0.1, 0.2
        else:
            # Quem desligou com o pé no pedal não quer que ele ligue de novo na mesma hora.
            self._soltou = self._soltou or pisado < 0.1
            mudar, espera = self._soltou and pisado > 0.3 and not andando, 0.1
        agora = self._relogio()
        if not mudar:
            self._mudar_desde = None
        elif self._mudar_desde is None:
            self._mudar_desde = agora
        elif agora - self._mudar_desde >= espera:
            self.ligado, self._mudar_desde = not self.ligado, None

    def _atualizar_marcha(self):
        if not self.leitura or not self.cfg["cambio_manual"]:
            self.cambio.reiniciar()
        elif usa_borboletas(self.cfg) and not self.ligado:
            self.cambio.esperar(self.leitura)  # fora do carro, as borboletas não trocam de marcha
        else:
            self.cambio.atualizar(self.leitura, self.cfg, self._relogio())

    def _conferir_piloto(self):
        """Freio, embreagem, ponto morto, ré ou desligar o volante: tudo cancela o piloto."""
        if self.piloto is None:
            return
        manual = self.cfg["cambio_manual"]
        if not (self.cfg["piloto"] and self.dirigindo) \
                or pressao(self.leitura, "freio", self.cfg) > 0.05 \
                or manual and (self.cambio.neutro or self.cambio.recusada or self.cambio.marcha == "R"
                               or embreagem_pisada(self.leitura, self.cfg)):
            self.piloto = None

    def _apertar_teclas(self, querem):
        for tecla in self._seguras - querem:
            self._teclar(tecla, False)
        for tecla in querem - self._seguras:
            self._teclar(tecla, True)
        self._seguras = querem

    def passo(self):
        self._garantir_virtual()
        inicio = time.perf_counter()
        self.leitura = corrigir_giro(self.volante.ler(), self.giro_real, self.cfg)
        amostras = self.amostras
        if amostras is not None and self.leitura:
            amostras.append(dict(self.leitura.eixos))
        fisicos = []
        if self.cfg["juntar_controle"] or self.cfg["auto_ligar"]:
            fisicos = [f for f in map(self._ler_controle, self.controles) if f]
        self._checar_atalhos()
        self._ligar_sozinho(fisicos)
        self._atualizar_marcha()
        self._conferir_piloto()

        saida, querem = NEUTRO, set()
        if self.leitura:
            x = self.direcao.atualizar(self.leitura.eixos["x"], self.cfg, self._relogio())
        else:
            self.direcao.reiniciar()
        if self.dirigindo:
            saida = montar(self.leitura, self.cfg, self.cambio.marcha, self.cambio.recusada,
                           self.cambio.trocando, self.piloto, x)
            querem = teclas(self.leitura, self.cfg)
        self._apertar_teclas(querem)
        if self.cfg["juntar_controle"]:
            for fisico in fisicos:
                saida = juntar(saida, fisico)
        self.saida = saida

        # Só envia mudanças: assim o volante parado não disputa com o mouse e o teclado.
        if self.virtual and saida != self._enviado:
            try:
                if self.virtual.enviar(saida):
                    self._enviado = saida
            except OSError as e:
                self.erro = str(e)
                self.virtual.fechar()
                self.virtual = None
        if self.leitura:
            self.latencia += ((time.perf_counter() - inicio) * 1000 - self.latencia) * 0.05
