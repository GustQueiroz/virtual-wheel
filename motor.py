"""Laço que lê o volante ~200 vezes por segundo e atualiza o controle virtual."""
import threading
import time

import dispositivos as disp
from mapeamento import NEUTRO, Cambio, juntar, montar


class Motor:
    def __init__(self, cfg, volante=None, criar_virtual=disp.ControleVirtual,
                 ler_controle=disp.ler_xinput, tecla=disp.tecla_apertada,
                 relogio=time.monotonic):
        self.cfg = cfg
        self.volante = volante or disp.Volante(cfg)
        self._criar_virtual = criar_virtual
        self._ler_controle = ler_controle
        self._tecla = tecla
        self._relogio = relogio
        self.virtual = None
        self.controles = []        # posições XInput dos controles físicos
        self.erro = ""
        self.sem_driver = False    # o ViGEmBus falta ou não responde
        self.driver_parado = False  # está instalado, mas não responde
        self.ligado = False        # modo volante
        self.leitura = None
        self.cambio = Cambio()
        self.saida = NEUTRO
        self.amostras = None       # lista durante a calibração
        self.pausado = False       # True enquanto a tela aprende um botão
        self._enviado = None
        self._teclas_antes = set()
        self._botoes_antes = 0
        self._proxima_tentativa = 0.0
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._laco, daemon=True)

    def iniciar(self):
        self._thread.start()

    def encerrar(self):
        self._parar.set()
        self._thread.join(timeout=3)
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
        teclas = {t for t in (self.cfg["tecla_alternar"], self.cfg["tecla_cambio"])
                  if t and self._tecla(t)}
        botoes = self.leitura.botoes if self.leitura else 0
        teclas_novas, botoes_novos = teclas - self._teclas_antes, botoes & ~self._botoes_antes
        self._teclas_antes, self._botoes_antes = teclas, botoes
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

    def _atualizar_marcha(self):
        if self.leitura and self.cfg["cambio_manual"]:
            self.cambio.atualizar(self.leitura, self.cfg, self._relogio())
        else:
            self.cambio.reiniciar()

    def passo(self):
        self._garantir_virtual()
        self.leitura = self.volante.ler()
        amostras = self.amostras
        if amostras is not None and self.leitura:
            amostras.append(dict(self.leitura.eixos))
        self._checar_atalhos()
        self._atualizar_marcha()

        saida = NEUTRO
        if self.ligado and self.leitura and amostras is None and not self.pausado:
            saida = montar(self.leitura, self.cfg, self.cambio.marcha, self.cambio.recusada)
        if self.cfg["juntar_controle"]:
            for i in self.controles:
                fisico = self._ler_controle(i)
                if fisico:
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
