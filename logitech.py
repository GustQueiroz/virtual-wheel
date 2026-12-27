"""Giro do volante ajustado pelo próprio app, sem abrir o programa do fabricante.

Vale para os Logitech que se configuram por HID++, o G920 e o G923 de Xbox. O volante passa a travar no
fim do giro escolhido. Outro programa pode mudar isso de novo, então o app confere de tempos em tempos.
"""
import ctypes
import threading
import time
from ctypes import wintypes as w

from dispositivos import _INVALIDO, _Guid, _Overlapped, interfaces, kernel32
from mapeamento import giro_necessario

ACEITAM = ("046D:C262", "046D:C26E", "046D:C26D")
MENOR, MAIOR = 180, 900  # giros que esses volantes aceitam

hid = ctypes.WinDLL("hid")
hid.HidD_GetPreparsedData.argtypes = [w.HANDLE, w.LPVOID]
hid.HidD_FreePreparsedData.argtypes = [w.LPVOID]
hid.HidP_GetCaps.argtypes = [w.LPVOID, w.LPVOID]
hid.HidD_FlushQueue.argtypes = [w.HANDLE]


class _Capacidades(ctypes.Structure):
    _fields_ = [("uso", w.USHORT), ("pagina", w.USHORT), ("entrada", w.USHORT), ("saida", w.USHORT),
                ("outros", w.USHORT * 28)]


class SemGiro(OSError):
    """O volante não respondeu ou não tem este ajuste."""


def _capacidades(caminho):
    h = kernel32.CreateFileW(caminho, 0, 3, None, 3, 0, None)
    if h == _INVALIDO:
        return _Capacidades()
    dados, capacidades = ctypes.c_void_p(), _Capacidades()
    if hid.HidD_GetPreparsedData(h, ctypes.byref(dados)):
        hid.HidP_GetCaps(dados, ctypes.byref(capacidades))
        hid.HidD_FreePreparsedData(dados)
    kernel32.CloseHandle(h)
    return capacidades


def _canais(aparelho):
    """[(caminho, bytes por mensagem)] em que o volante pode responder, do maior para o menor."""
    guid = _Guid()
    hid.HidD_GetHidGuid(ctypes.byref(guid))
    marca = "vid_{}&pid_{}".format(*aparelho.lower().split(":"))
    achados = []
    for caminho in interfaces(guid):
        if marca in caminho.lower():
            c = _capacidades(caminho)
            if c.pagina >= 0xFF00 and c.saida >= 20 and c.entrada >= 20:
                achados.append((caminho, c.entrada, c.saida))
    return sorted(achados, key=lambda c: -c[2])


class CanalLogitech:
    """Conversa com o volante: cada pedido é uma mensagem e a resposta vem em outra."""
    PROGRAMA = 0x0B    # vai em cada pedido e volta na resposta, para separar das do G HUB
    FORCA = 0x81, 0x23  # número do recurso de força, que inclui o giro
    LER, DEFINIR = 0x50, 0x60
    ESPERA = 0.4       # segundos

    def __init__(self, aparelho):
        self._h = self._recurso = None
        for caminho, self._entrada, self._saida in _canais(aparelho):
            h = kernel32.CreateFileW(caminho, 0xC0000000, 3, None, 3, 0x40000000, None)
            if h == _INVALIDO:
                continue
            self._h = h
            try:
                # A posição do recurso muda de um volante para outro; o 0 é o índice de todos.
                self._recurso = self._pedir(0, 0, *self.FORCA)[0]
            except OSError:
                pass
            if self._recurso:
                return
            self.fechar()
        raise SemGiro

    def _transferir(self, funcao, dados, segundos):
        """Lê ou escreve sem nunca ficar preso. False se o tempo acabou."""
        espera = _Overlapped(evento=kernel32.CreateEventW(None, True, False, None))
        o, feitos = ctypes.byref(espera), w.DWORD()
        try:
            if not funcao(self._h, dados, len(dados), None, o) and ctypes.get_last_error() != 997:
                raise ctypes.WinError(ctypes.get_last_error())
            pronto = kernel32.WaitForSingleObject(espera.evento, max(0, round(segundos * 1000))) == 0
            if not pronto:
                kernel32.CancelIoEx(self._h, o)
            # Mesmo cancelado, o Windows só larga a memória depois desta espera.
            terminou = kernel32.GetOverlappedResult(self._h, o, ctypes.byref(feitos), True)
            if pronto and not terminou:
                raise ctypes.WinError(ctypes.get_last_error())
            return bool(terminou)
        finally:
            kernel32.CloseHandle(espera.evento)

    def _pedir(self, recurso, funcao, *parametros):
        pedido = (ctypes.c_ubyte * self._saida)(0x11 if self._saida == 20 else 0x12, 0xFF, recurso,
                                                funcao | self.PROGRAMA, *parametros)
        hid.HidD_FlushQueue(self._h)
        if not self._transferir(kernel32.WriteFile, pedido, self.ESPERA):
            raise SemGiro
        limite = time.monotonic() + self.ESPERA
        while (falta := limite - time.monotonic()) > 0:
            resposta = (ctypes.c_ubyte * self._entrada)()
            if not self._transferir(kernel32.ReadFile, resposta, falta):
                break
            if resposta[2] == recurso and resposta[3] == pedido[3]:
                return bytes(resposta[4:])
            if resposta[2] == 0xFF and resposta[3] == recurso and resposta[4] == pedido[3]:
                break  # o volante recusou
        raise SemGiro

    def ler(self):
        return int.from_bytes(self._pedir(self._recurso, self.LER)[:2], "big")

    def definir(self, graus):
        self._pedir(self._recurso, self.DEFINIR, *graus.to_bytes(2, "big"))

    def fechar(self):
        if self._h is not None:
            kernel32.CloseHandle(self._h)
            self._h = None


class Giro:
    """Thread que mantém o giro do volante igual ao pedido na tela e devolve o de antes ao sair."""
    CONFERIR = 2  # segundos entre uma conferência e outra, e também entre as tentativas

    def __init__(self, motor, abrir=CanalLogitech, relogio=time.monotonic):
        self.motor, self._abrir, self._relogio = motor, abrir, relogio
        self.estado = ""  # "", "giro_ok" ou "giro_sem": chaves de idiomas.py
        self._canal = self._alvo = self._aparelho = None
        self._proxima = 0.0
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._laco, daemon=True)

    def iniciar(self):
        self._thread.start()

    def encerrar(self):
        self._parar.set()
        if self._thread.is_alive():
            self._thread.join(timeout=3)

    def _laco(self):
        while not self._parar.is_set():
            self.passo()
            self._parar.wait(0.3)
        self.devolver()

    def _fechar(self):
        if self._canal:
            self._canal.fechar()
        self._canal = None

    def devolver(self):
        """O volante volta ao giro que o programa do fabricante usa."""
        if self._canal:
            try:
                self._canal.definir(self._no_limite(self.motor.cfg["graus_ghub"]))
            except OSError:
                pass  # o cabo pode ter saído
        self._fechar()
        self.motor.giro_real = self._alvo = None
        self.estado, self._proxima = "", 0.0

    @staticmethod
    def _no_limite(graus):
        return max(MENOR, min(MAIOR, round(graus)))

    def passo(self):
        motor = self.motor
        aparelho = motor.volante.aparelho if motor.volante.conectado else ""
        if not motor.cfg["giro_pelo_app"] or aparelho not in ACEITAM or aparelho != self._aparelho:
            if self._alvo is not None:
                self.devolver()
            self._aparelho = aparelho
            if not motor.cfg["giro_pelo_app"] or aparelho not in ACEITAM:
                return
        # De 5 em 5: o centro marcado nunca é exato, e pedir 601 no lugar de 600 só confundiria.
        alvo = self._no_limite(5 * round(giro_necessario(motor.cfg) / 5))
        if alvo != self._alvo:  # ainda pode estar arrastando a régua: só vale quando ela parar
            self._alvo, self._proxima = alvo, 0.0
            return
        if self._relogio() < self._proxima:
            return
        self._proxima = self._relogio() + self.CONFERIR
        try:
            self._canal = self._canal or self._abrir(aparelho)
            atual = self._canal.ler()
            if atual != alvo:
                self._canal.definir(alvo)
                atual = self._canal.ler()
            motor.giro_real = atual
            self.estado = "giro_ok" if atual == alvo else "giro_sem"
        except OSError:
            self._fechar()  # o último giro conhecido continua valendo nas contas
            self.estado = "giro_sem"
