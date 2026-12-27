"""Acesso ao Windows: volante (winmm), controle físico (XInput) e controle virtual (ViGEmBus)."""
import ctypes
import threading
import time
import winreg
from ctypes import wintypes as w

import volantes
from mapeamento import EIXOS, NEUTRO, Leitura, Pad

winmm = ctypes.WinDLL("winmm")
user32 = ctypes.WinDLL("user32")
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
setupapi = ctypes.WinDLL("setupapi", use_last_error=True)
xinput = ctypes.WinDLL("xinput1_4")
dwmapi = ctypes.WinDLL("dwmapi")


# ---------------------------------------------------------------- volante

class _JoyCaps(ctypes.Structure):
    _fields_ = [("wMid", w.WORD), ("wPid", w.WORD), ("nome", w.WCHAR * 32),
                ("numeros", w.UINT * 19), ("reg", w.WCHAR * 32), ("oem", w.WCHAR * 260)]


class _JoyInfo(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("flags", w.DWORD), *((e, w.DWORD) for e in EIXOS),
                ("botoes", w.DWORD), ("num_botao", w.DWORD), ("pov", w.DWORD),
                ("r1", w.DWORD), ("r2", w.DWORD)]


CONTROLE_VIRTUAL = "045E:028E"  # é o que o próprio app cria; não pode virar volante


def nome_no_windows(aparelho):
    """Nome que o Windows dá ao aparelho, ou o próprio número se não houver."""
    chave = r"System\CurrentControlSet\Control\MediaProperties\PrivateProperties\Joystick\OEM" \
            r"\VID_{}&PID_{}".format(*aparelho.split(":"))
    for raiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(raiz, chave) as k:
                nome = winreg.QueryValueEx(k, "OEMName")[0]
            if isinstance(nome, str) and nome.strip():
                return nome.strip()
        except OSError:
            pass
    return aparelho


class Volante:
    """Acha o volante, lê e, se o cabo sair, volta sozinho quando ele for reconectado."""
    RUIDO = 16  # ~0,2 grau: evita que o tremor do sensor conte como movimento
    ESPERA = 2  # segundos entre uma busca e outra

    def __init__(self, cfg=None):
        self._cfg = cfg if cfg is not None else {"volante": "", "aparelho": ""}
        self._pedido = self._cfg["volante"]
        self._trava = threading.Lock()  # a tela lista os aparelhos enquanto o motor lê
        self.aparelho = ""  # "VVVV:PPPP" do volante em uso, ou do último
        self.caiu = False   # True entre a desconexão e a volta
        self._id = None
        self._proxima_busca = 0.0
        self._inicial = None
        self.vivo = False  # True depois do primeiro movimento real
        self._x = None

    @property
    def conectado(self):
        return self._id is not None

    def _ligados(self):
        """{aparelho: posição no winmm} do que está conectado agora."""
        winmm.joyConfigChanged(0)
        caps, achados = _JoyCaps(), {}
        for i in range(winmm.joyGetNumDevs()):
            if winmm.joyGetDevCapsW(i, ctypes.byref(caps), ctypes.sizeof(caps)) == 0 \
                    and self._ler_bruto(i):
                achados.setdefault(f"{caps.wMid:04X}:{caps.wPid:04X}", i)
        achados.pop(CONTROLE_VIRTUAL, None)
        return achados

    def _buscar(self):
        """(aparelho, posição) do volante a usar, ou None."""
        ligados = self._ligados()
        if self._pedido:
            escolha = self._pedido if self._pedido in ligados else None
        else:  # sem escolha na tela: o último usado e, se não estiver, qualquer um conhecido
            escolha = next((a for a in (self._cfg["aparelho"], *ligados)
                            if a in ligados and volantes.conhecido(a)), None)
        return (escolha, ligados[escolha]) if escolha else None

    def listar(self):
        """Aparelhos conectados que podem ser um volante."""
        with self._trava:
            ligados = self._ligados()
            if self._id is not None:  # procurar de novo pode mudar a posição de cada um
                self._id = ligados.get(self.aparelho)
            return list(ligados)

    @staticmethod
    def _ler_bruto(i):
        info = _JoyInfo(tamanho=ctypes.sizeof(_JoyInfo), flags=0xFF)
        if winmm.joyGetPosEx(i, ctypes.byref(info)):
            return None
        return Leitura({e: getattr(info, e) for e in EIXOS}, info.botoes, info.pov)

    def ler(self):
        """Leitura atual, ou None se desconectado ou ainda sem nenhum movimento."""
        with self._trava:
            return self._ler()

    def _ler(self):
        if self._pedido != self._cfg["volante"]:  # escolheram outro na tela
            self._pedido = self._cfg["volante"]
            self._id, self.caiu, self._proxima_busca = None, False, 0.0
        if self._id is None:
            if time.monotonic() < self._proxima_busca:
                return None
            self._proxima_busca = time.monotonic() + self.ESPERA
            achado = self._buscar()
            self._inicial, self.vivo, self._x = None, False, None
            if achado is None:
                return None
            self.aparelho, self._id = achado
            self.caiu = False
        leitura = self._ler_bruto(self._id)
        if leitura is None:
            self._id, self.vivo, self.caiu = None, False, True
            return None
        # Antes do primeiro movimento o Windows devolve valores inventados (pedais a 50%).
        if not self.vivo:
            if self._inicial is None:
                self._inicial = leitura
            if leitura == self._inicial:
                return None
            self.vivo = True
        x = leitura.eixos["x"]
        if self._x is None or abs(x - self._x) >= self.RUIDO:
            self._x = x
        leitura.eixos["x"] = self._x
        return leitura


# ---------------------------------------------------------------- controle físico

class _XEstado(ctypes.Structure):
    # c_ubyte, e não w.BYTE: no ctypes o w.BYTE tem sinal e gatilho acima de 127 ficaria negativo.
    _fields_ = [("pacote", w.DWORD), ("botoes", w.WORD), ("lt", ctypes.c_ubyte), ("rt", ctypes.c_ubyte),
                ("lx", w.SHORT), ("ly", w.SHORT), ("rx", w.SHORT), ("ry", w.SHORT)]


def ler_xinput(indice):
    e = _XEstado()
    if xinput.XInputGetState(indice, ctypes.byref(e)):
        return None
    return Pad(e.botoes, e.lt, e.rt, e.lx, e.ly, e.rx, e.ry)


# ---------------------------------------------------------------- teclado

# As que servem de atalho do app, porque os jogos quase não usam.
TECLAS = {**{f"F{n}": 0x6F + n for n in range(1, 13)},
          "Insert": 0x2D, "Home": 0x24, "End": 0x23, "Pause": 0x13, "Scroll Lock": 0x91}
# As que um botão do volante pode apertar.
TECLADO = {**{c: ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"},
           "Space": 0x20, "Enter": 0x0D, "Tab": 0x09, "Esc": 0x1B, "Backspace": 0x08,
           "Shift": 0xA0, "Ctrl": 0xA2, "Alt": 0xA4,
           "↑": 0x26, "↓": 0x28, "←": 0x25, "→": 0x27,
           "Page Up": 0x21, "Page Down": 0x22, "Delete": 0x2E,
           **{t: TECLAS[t] for t in (*(f"F{n}" for n in range(1, 13)), "Insert", "Home", "End")}}
# Ficam no bloco à esquerda do numérico; sem esta marca, o jogo receberia as do numérico.
_ESTENDIDAS = {"↑", "↓", "←", "→", "Page Up", "Page Down", "Delete", "Insert", "Home", "End"}


class _Teclado(ctypes.Structure):
    _fields_ = [("vk", w.WORD), ("codigo", w.WORD), ("flags", w.DWORD), ("hora", w.DWORD),
                ("extra", ctypes.c_size_t)]


class _Entrada(ctypes.Structure):
    # O Windows reserva aqui espaço para um evento de mouse, que é o maior dos três tipos.
    _fields_ = [("tipo", w.DWORD), ("tecla", _Teclado), ("sobra", ctypes.c_ubyte * 8)]


def tecla_apertada(nome):
    vk = TECLAS.get(nome) or TECLADO.get(nome)
    return bool(vk and user32.GetAsyncKeyState(vk) & 0x8000)


def teclar(nome, apertar):
    """Aperta ou solta uma tecla, pela posição dela no teclado, que é o que os jogos leem."""
    codigo = user32.MapVirtualKeyW(TECLADO[nome], 0)
    flags = 0x8 | (0x1 if nome in _ESTENDIDAS else 0) | (0 if apertar else 0x2)
    entrada = _Entrada(tipo=1, tecla=_Teclado(codigo=codigo, flags=flags))
    user32.SendInput(1, ctypes.byref(entrada), ctypes.sizeof(entrada))


# ---------------------------------------------------------------- janelas

def barra_escura(hwnd):
    """Barra de título escura, para uma janela que ainda não apareceu.

    Versões do Windows sem essa opção apenas ignoram o pedido.
    """
    dwmapi.DwmSetWindowAttribute(janela_principal(hwnd), 20, ctypes.byref(w.BOOL(True)), 4)


def janela_principal(hwnd):
    """A janela de verdade em volta do controle que o Tk informa."""
    return user32.GetAncestor(hwnd, 2)


def ignorar_mouse(hwnd):
    """Deixa a janela sem foco, fora da barra de tarefas e com os cliques passando através dela."""
    raiz = janela_principal(hwnd)
    estilo = user32.GetWindowLongW(raiz, -20)
    # LAYERED | TRANSPARENT | TOOLWINDOW | NOACTIVATE
    user32.SetWindowLongW(raiz, -20, estilo | 0x80000 | 0x20 | 0x80 | 0x8000000)


def ja_aberto():
    """True se já houver outra cópia do app. Duas leriam a saída uma da outra e travariam o acelerador."""
    kernel32.CreateMutexW(None, False, "VolanteVirtual")  # o Windows libera quando o app fecha
    return ctypes.get_last_error() == 183


def avisar(texto):
    user32.MessageBoxW(None, texto, "Virtual Wheel", 0x40)


# ---------------------------------------------------------------- idioma

def idioma_do_windows():
    """Idioma da interface do Windows, ou inglês se não for um dos que o app tem."""
    principal = kernel32.GetUserDefaultUILanguage() & 0x3FF
    return {0x16: "pt", 0x09: "en", 0x0A: "es", 0x0C: "fr"}.get(principal, "en")


# ---------------------------------------------------------------- controle virtual

class _Guid(ctypes.Structure):
    _fields_ = [("a", w.DWORD), ("b", w.WORD), ("c", w.WORD), ("d", ctypes.c_ubyte * 8)]


class _Interface(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("guid", _Guid), ("flags", w.DWORD), ("r", ctypes.c_size_t)]


class _Detalhe(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("caminho", w.WCHAR * 512)]


class _Simples(ctypes.Structure):
    """CHECK_VERSION, UNPLUG_TARGET e WAIT_DEVICE_READY têm este mesmo formato."""
    _fields_ = [("tamanho", w.ULONG), ("valor", w.ULONG)]


class _Plugar(ctypes.Structure):
    _fields_ = [("tamanho", w.ULONG), ("serial", w.ULONG), ("tipo", ctypes.c_int),
                ("vid", w.USHORT), ("pid", w.USHORT)]


class _Enviar(ctypes.Structure):
    _fields_ = [("tamanho", w.ULONG), ("serial", w.ULONG), ("botoes", w.USHORT),
                ("lt", ctypes.c_ubyte), ("rt", ctypes.c_ubyte),
                ("lx", w.SHORT), ("ly", w.SHORT), ("rx", w.SHORT), ("ry", w.SHORT)]


class _Aviso(ctypes.Structure):
    """O que o jogo mandou de volta para o controle: vibração e a luz do número do jogador."""
    _fields_ = [("tamanho", w.ULONG), ("serial", w.ULONG), ("grande", ctypes.c_ubyte),
                ("pequeno", ctypes.c_ubyte), ("luz", ctypes.c_ubyte)]


class _Overlapped(ctypes.Structure):
    _fields_ = [("a", ctypes.c_size_t), ("b", ctypes.c_size_t), ("c", ctypes.c_ulonglong),
                ("evento", w.HANDLE)]


GUID_VIGEM = _Guid(0x96E42B22, 0xF5E9, 0x42F8,
                   (ctypes.c_ubyte * 8)(0xB0, 0x43, 0xED, 0x0F, 0x93, 0x2F, 0x01, 0x4F))


def _ioctl(funcao, acesso=2):  # 2 = só escrever, 3 = ler e escrever
    return 0x2A << 16 | acesso << 14 | (0x801 + funcao) << 2


PLUGAR, DESPLUGAR, VERSAO, ESPERAR = (_ioctl(n) for n in range(4))
AVISO, ENVIAR = _ioctl(0x200, 3), _ioctl(0x201)
NAO_PRONTO = 259  # o Windows ainda não pediu dados ao controle virtual; é só reenviar

# Valores minúsculos (menos de 4% do curso), que nenhum jogo percebe.
ASSINATURA = Pad(lx=1237, ly=-731, rx=411, ry=-953)

_INVALIDO = ctypes.c_void_p(-1).value
setupapi.SetupDiGetClassDevsW.restype = w.HANDLE
setupapi.SetupDiGetClassDevsW.argtypes = [w.LPVOID, w.LPCWSTR, w.HWND, w.DWORD]
setupapi.SetupDiEnumDeviceInterfaces.argtypes = [w.HANDLE, w.LPVOID, w.LPVOID, w.DWORD, w.LPVOID]
setupapi.SetupDiGetDeviceInterfaceDetailW.argtypes = [w.HANDLE, w.LPVOID, w.LPVOID, w.DWORD,
                                                      w.LPVOID, w.LPVOID]
setupapi.SetupDiDestroyDeviceInfoList.argtypes = [w.HANDLE]
kernel32.CreateMutexW.restype = w.HANDLE
kernel32.CreateMutexW.argtypes = [w.LPVOID, w.BOOL, w.LPCWSTR]
user32.GetAncestor.restype = w.HWND
user32.GetAncestor.argtypes = [w.HWND, w.UINT]
user32.GetWindowLongW.argtypes = [w.HWND, ctypes.c_int]
dwmapi.DwmSetWindowAttribute.argtypes = [w.HWND, w.DWORD, w.LPVOID, w.DWORD]
user32.SetWindowLongW.argtypes = [w.HWND, ctypes.c_int, w.LONG]
kernel32.CreateFileW.restype = w.HANDLE
kernel32.CreateFileW.argtypes = [w.LPCWSTR, w.DWORD, w.DWORD, w.LPVOID, w.DWORD, w.DWORD, w.HANDLE]
kernel32.DeviceIoControl.argtypes = [w.HANDLE, w.DWORD, w.LPVOID, w.DWORD, w.LPVOID, w.DWORD,
                                     w.LPVOID, w.LPVOID]
kernel32.CloseHandle.argtypes = [w.HANDLE]
kernel32.CreateEventW.restype = w.HANDLE
kernel32.CreateEventW.argtypes = [w.LPVOID, w.BOOL, w.BOOL, w.LPCWSTR]
kernel32.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
kernel32.GetOverlappedResult.argtypes = [w.HANDLE, w.LPVOID, w.LPVOID, w.BOOL]
kernel32.CancelIoEx.argtypes = [w.HANDLE, w.LPVOID]
kernel32.ReadFile.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPVOID, w.LPVOID]
kernel32.WriteFile.argtypes = [w.HANDLE, w.LPVOID, w.DWORD, w.LPVOID, w.LPVOID]
user32.SendInput.argtypes = [w.UINT, w.LPVOID, ctypes.c_int]


class SemDriver(Exception):
    """O ViGEmBus não está instalado ou não está funcionando."""


def driver_instalado():
    """O ViGEmBus está registrado no Windows, mesmo que não esteja funcionando?"""
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Services\ViGEmBus"):
            return True
    except OSError:
        return False


def interfaces(guid):
    """Caminhos dos aparelhos ligados que têm esta interface."""
    lista = setupapi.SetupDiGetClassDevsW(ctypes.byref(guid), None, None, 0x12)
    if lista == _INVALIDO:
        return
    try:
        item, n = _Interface(tamanho=ctypes.sizeof(_Interface)), 0
        while setupapi.SetupDiEnumDeviceInterfaces(lista, None, ctypes.byref(guid), n, ctypes.byref(item)):
            detalhe = _Detalhe(tamanho=8 if ctypes.sizeof(ctypes.c_void_p) == 8 else 6)
            if not setupapi.SetupDiGetDeviceInterfaceDetailW(
                    lista, ctypes.byref(item), ctypes.byref(detalhe), ctypes.sizeof(detalhe), None, None):
                raise ctypes.WinError(ctypes.get_last_error())
            yield detalhe.caminho
            n += 1
    finally:
        setupapi.SetupDiDestroyDeviceInfoList(lista)


def _caminho_vigem():
    caminho = next(interfaces(GUID_VIGEM), None)
    if caminho is None:
        raise SemDriver
    return caminho


class ControleVirtual:
    def __init__(self):
        self._serial = None
        self.indice = None  # posição (0 a 3) no XInput, ou None se não foi possível descobrir
        self.motores = 0, 0  # vibração pedida pelo jogo, de 0 a 255: motor grande e pequeno
        self._ouvinte = None
        self._h = kernel32.CreateFileW(_caminho_vigem(), 0xC0000000, 3, None, 3, 0x80, None)
        if self._h == _INVALIDO:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            self._chamar(VERSAO, _Simples(valor=1))
            for serial in range(1, 17):
                try:
                    self._chamar(PLUGAR, _Plugar(serial=serial, tipo=0, vid=0x045E, pid=0x028E))
                except OSError:
                    continue  # número já usado por outro programa
                self._serial = serial
                break
            else:
                raise OSError("erro_recusou")  # chave de idiomas.py
            try:
                self._chamar(ESPERAR, _Simples(valor=self._serial))
            except OSError:
                time.sleep(1)  # versões antigas do driver não têm esta chamada
            self.indice = self._descobrir_indice()
            self._enviar_com_espera(NEUTRO)
        except BaseException:
            self.fechar()
            raise

    def _chamar(self, codigo, dados):
        dados.tamanho = ctypes.sizeof(dados)
        lidos = w.DWORD()
        p, n = ctypes.byref(dados), ctypes.sizeof(dados)
        if not kernel32.DeviceIoControl(self._h, codigo, p, n, None, 0, ctypes.byref(lidos), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return dados

    def enviar(self, pad):
        """Envia o estado. False = o driver ainda não estava pronto; tente de novo."""
        try:
            self._chamar(ENVIAR, _Enviar(0, self._serial, *pad))
        except OSError as e:
            if e.winerror == NAO_PRONTO:
                return False
            raise
        return True

    def _enviar_com_espera(self, pad, segundos=3):
        limite = time.monotonic() + segundos
        while not self.enviar(pad) and time.monotonic() < limite:
            time.sleep(0.01)

    def _descobrir_indice(self, segundos=3):
        """Envia uma assinatura e vê em que posição ela aparece.

        O driver tem uma chamada para isso, mas a versão 1.22 responde 0 mesmo quando a
        posição 0 é de outro controle. Errar aqui faria o app ler a própria saída.
        """
        self._enviar_com_espera(ASSINATURA)
        limite = time.monotonic() + segundos
        while time.monotonic() < limite:
            for i in range(4):
                if ler_xinput(i) == ASSINATURA:
                    return i
            time.sleep(0.02)
        return None

    def ouvir_vibracao(self):
        """Passa a manter self.motores em dia. Pode ser chamada quantas vezes quiser."""
        if self._ouvinte is None:
            self._ouvinte = threading.Thread(target=self._ouvir, daemon=True)
            self._ouvinte.start()

    def _ouvir(self):
        # O driver só responde quando o jogo muda a vibração. Outro handle, com espera à parte
        # (0x40000000), para essa demora não prender o envio dos comandos.
        h = kernel32.CreateFileW(_caminho_vigem(), 0xC0000000, 3, None, 3, 0x40000080, None)
        if h == _INVALIDO:
            return
        evento = kernel32.CreateEventW(None, True, False, None)
        aviso, espera, lidos = _Aviso(), _Overlapped(evento=evento), w.DWORD()
        p, o = ctypes.byref(aviso), ctypes.byref(espera)
        n = aviso.tamanho = ctypes.sizeof(aviso)
        try:
            while self._h is not None:
                aviso.serial = self._serial
                if not kernel32.DeviceIoControl(h, AVISO, p, n, p, n, ctypes.byref(lidos), o) \
                        and ctypes.get_last_error() != 997:  # 997 = aceito, a resposta vem depois
                    break
                while kernel32.WaitForSingleObject(evento, 200) == 258 and self._h is not None:
                    pass
                if self._h is None:
                    kernel32.CancelIoEx(h, o)
                if not kernel32.GetOverlappedResult(h, o, ctypes.byref(lidos), True):
                    break
                self.motores = aviso.grande, aviso.pequeno
        finally:
            self.motores = 0, 0
            kernel32.CloseHandle(h)
            kernel32.CloseHandle(evento)

    def fechar(self):
        if self._h is None:
            return
        if self._serial is not None:
            try:
                self._chamar(DESPLUGAR, _Simples(valor=self._serial))
            except OSError:
                pass  # fechar o handle também remove o controle
        kernel32.CloseHandle(self._h)
        self._h = None
