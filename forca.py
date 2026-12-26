"""Força no volante de verdade: a vibração que o jogo manda e a mola que puxa para o centro.

Usa o DirectInput, que fala com qualquer volante com force feedback. Ele exige uso exclusivo: enquanto o
app segura o volante, a mola do programa do fabricante para. Por isso ele só é aberto quando precisa.
"""
import ctypes
import threading
import time
from ctypes import wintypes as w

from dispositivos import _Guid

MAXIMO = 10000  # escala de força do DirectInput
_PERDEU = {-2147024866, -2147024884}  # 8007001E e 8007000C: outro programa tomou o volante


def _guid(a, b, c, final):
    return _Guid(a, b, c, (ctypes.c_ubyte * 8).from_buffer_copy(bytes.fromhex(final)))


_IID = _guid(0xBF798031, 0x483A, 0x4DA2, "AA995D64ED369700")
_EIXO_X = _guid(0xA36D02E0, 0xC9F3, 0x11CF, "BFC7444553540000")
_ONDA = _guid(0x13541C23, 0x8E33, 0x11D0, "9AD000A0C9A06E35")
_MOLA = _guid(0x13541C27, 0x8E33, 0x11D0, "9AD000A0C9A06E35")


class _Aparelho(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("instancia", _Guid), ("produto", _Guid), ("tipo", w.DWORD),
                ("nome", w.WCHAR * 260), ("modelo", w.WCHAR * 260), ("driver", _Guid),
                ("pagina", w.WORD), ("uso", w.WORD)]


class _Objeto(ctypes.Structure):
    _fields_ = [("guid", ctypes.POINTER(_Guid)), ("posicao", w.DWORD), ("tipo", w.DWORD),
                ("flags", w.DWORD)]


class _Formato(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("tamanho_objeto", w.DWORD), ("flags", w.DWORD),
                ("tamanho_dados", w.DWORD), ("quantos", w.DWORD), ("objetos", ctypes.POINTER(_Objeto))]


class _Propriedade(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("cabecalho", w.DWORD), ("objeto", w.DWORD), ("como", w.DWORD),
                ("valor", w.DWORD)]


class Onda(ctypes.Structure):
    _fields_ = [("forca", w.DWORD), ("desvio", w.LONG), ("fase", w.DWORD), ("periodo", w.DWORD)]


class Mola(ctypes.Structure):
    _fields_ = [("centro", w.LONG), ("direita", w.LONG), ("esquerda", w.LONG),
                ("limite_direita", w.DWORD), ("limite_esquerda", w.DWORD), ("folga", w.LONG)]


class _Efeito(ctypes.Structure):
    _fields_ = [("tamanho", w.DWORD), ("flags", w.DWORD), ("duracao", w.DWORD), ("amostra", w.DWORD),
                ("ganho", w.DWORD), ("gatilho", w.DWORD), ("repeticao", w.DWORD), ("eixos", w.DWORD),
                ("lista_eixos", ctypes.POINTER(w.DWORD)), ("direcoes", ctypes.POINTER(w.LONG)),
                ("envelope", w.LPVOID), ("tamanho_dados", w.DWORD), ("dados", w.LPVOID),
                ("atraso", w.DWORD)]


_ACHOU = ctypes.WINFUNCTYPE(w.BOOL, ctypes.POINTER(_Aparelho), w.LPVOID)


def _chamar(objeto, posicao, *argumentos):
    """Chama um método COM pela posição dele na tabela do objeto. Erro vira OSError."""
    tabela = ctypes.cast(objeto, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
    tipos = [ctypes.c_void_p if a is None or not isinstance(a, int) else ctypes.c_size_t
             for a in argumentos]
    funcao = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *tipos)(tabela[posicao])
    resposta = funcao(objeto, *(ctypes.cast(a, ctypes.c_void_p) if t is ctypes.c_void_p and a is not None
                                else a for a, t in zip(argumentos, tipos)))
    if resposta < 0:
        raise OSError(resposta, f"DirectInput {resposta & 0xFFFFFFFF:08X}")
    return resposta


def _soltar(objeto):
    if objeto:
        _chamar(objeto, 2)  # Release


class SemForca(Exception):
    """O volante não tem force feedback ou não aceita os efeitos que o app usa."""


class VolanteComForca:
    """Um volante aberto com uso exclusivo. Tudo tem que ser chamado na mesma thread."""

    def __init__(self, aparelho, janela):
        self._di, self._volante, self._efeitos = ctypes.c_void_p(), ctypes.c_void_p(), {}
        self._aberto = False
        try:
            dinput8 = ctypes.WinDLL("dinput8")
            kernel32 = ctypes.WinDLL("kernel32")
            kernel32.GetModuleHandleW.restype = w.HMODULE
            kernel32.GetModuleHandleW.argtypes = [w.LPCWSTR]
            criar = dinput8.DirectInput8Create
            criar.restype = ctypes.c_long
            criar.argtypes = [w.HMODULE, w.DWORD, w.LPVOID, w.LPVOID, w.LPVOID]
            if criar(kernel32.GetModuleHandleW(None), 0x0800, ctypes.byref(_IID),
                     ctypes.byref(self._di), None) < 0:
                raise SemForca
            instancia = self._achar(aparelho)
            _chamar(self._di, 3, ctypes.pointer(instancia), ctypes.pointer(self._volante), None)
            self._preparar(janela)
        except BaseException:
            self.fechar()
            raise

    def _achar(self, aparelho):
        fabricante, produto = (int(n, 16) for n in aparelho.split(":"))
        achados = []

        def viu(item, _):
            if item.contents.produto.a == produto << 16 | fabricante:
                achados.append(_Guid.from_buffer_copy(item.contents.instancia))
            return not achados
        retorno = _ACHOU(viu)
        # Só os conectados (1) e com force feedback (0x100), entre os controles de jogo (4).
        _chamar(self._di, 4, 4, retorno, None, 0x101)
        if not achados:
            raise SemForca
        return achados[0]

    def _preparar(self, janela):
        # O app lê o volante por outro caminho; aqui basta o eixo que recebe a força.
        eixo = _Objeto(ctypes.pointer(_EIXO_X), 0, 0x80FFFF03, 0)
        formato = _Formato(ctypes.sizeof(_Formato), ctypes.sizeof(_Objeto), 1, 4, 1, ctypes.pointer(eixo))
        _chamar(self._volante, 11, ctypes.pointer(formato))
        _chamar(self._volante, 13, janela, 1 | 8)  # exclusivo, mesmo sem estar em primeiro plano
        centralizar = _Propriedade(ctypes.sizeof(_Propriedade), 16, 0, 0, 0)
        try:
            _chamar(self._volante, 6, 9, ctypes.pointer(centralizar))  # desliga a mola do driver
        except OSError:
            pass  # nem todo driver tem esta opção
        _chamar(self._volante, 7)
        self._aberto = True

    def aplicar(self, nome, dados):
        """Liga o efeito ou só atualiza a força, se ele já estiver ligado."""
        guid = _ONDA if isinstance(dados, Onda) else _MOLA
        eixo, direcao = w.DWORD(0), w.LONG(1 if isinstance(dados, Onda) else 0)
        efeito = _Efeito(tamanho=ctypes.sizeof(_Efeito), flags=0x12, duracao=0xFFFFFFFF, ganho=MAXIMO,
                         gatilho=0xFFFFFFFF, eixos=1, lista_eixos=ctypes.pointer(eixo),
                         direcoes=ctypes.pointer(direcao), tamanho_dados=ctypes.sizeof(dados),
                         dados=ctypes.cast(ctypes.pointer(dados), w.LPVOID))
        if nome in self._efeitos:
            _chamar(self._efeitos[nome], 6, ctypes.pointer(efeito), 0x100)
            return
        novo = ctypes.c_void_p()
        try:
            _chamar(self._volante, 18, ctypes.pointer(guid), ctypes.pointer(efeito), ctypes.pointer(novo),
                    None)
        except OSError as e:
            if e.errno in _PERDEU:
                raise
            raise SemForca from None
        self._efeitos[nome] = novo
        _chamar(novo, 7, 1, 0)

    def parar(self, nome):
        efeito = self._efeitos.pop(nome, None)
        if efeito:
            try:
                _chamar(efeito, 8)
            finally:
                _soltar(efeito)

    def fechar(self):
        for nome in list(self._efeitos):
            try:
                self.parar(nome)
            except OSError:
                pass  # o cabo pode ter saído
        try:
            if self._aberto:
                _chamar(self._volante, 8)
        except OSError:
            pass
        _soltar(self._volante)
        _soltar(self._di)
        self._volante = self._di = None
        self._aberto = False


def onda(motores, intensidade):
    """Vibração do controle (motor grande e pequeno, 0 a 255) -> tremor do volante."""
    grande, pequeno = motores
    # O motor pequeno do controle é mais fraco e mais rápido que o grande.
    forca = max(grande, pequeno * 0.6) / 255 * intensidade / 100
    return Onda(forca=round(forca * MAXIMO), periodo=50_000 if grande >= pequeno * 0.6 else 25_000)


def mola(cfg):
    """Mola que puxa para o centro escolhido pelo usuário."""
    por_grau = MAXIMO / (cfg["graus_ghub"] / 2)
    centro = (cfg["centro"] - 32767) / 32767 * MAXIMO + cfg["centro_ajuste"] * por_grau
    forca = round(cfg["mola"] / 100 * MAXIMO)
    dureza = min(MAXIMO, 2 * forca)  # chega na força pedida já na metade do giro
    return Mola(centro=round(max(-MAXIMO, min(MAXIMO, centro))), direita=dureza, esquerda=dureza,
                limite_direita=forca, limite_esquerda=forca, folga=round(cfg["centro_neutro"] * por_grau))


class Forca:
    """Thread que segue o motor: abre o volante quando há força para fazer e solta quando não há."""
    TENTAR = 3  # segundos entre uma tentativa e outra

    def __init__(self, motor, janela, abrir=VolanteComForca, relogio=time.monotonic):
        self.motor, self._janela, self._abrir, self._relogio = motor, janela, abrir, relogio
        self.estado = ""  # "", "forca_ok", "forca_sem" ou "forca_ocupado": chaves de idiomas.py
        self._volante = None
        self._aparelho = ""
        self._ultimo = {}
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
            time.sleep(0.015 if self._volante else 0.1)
        self._fechar()

    def _fechar(self):
        if self._volante:
            self._volante.fechar()
        self._volante, self._ultimo = None, {}

    def _querem(self):
        """{nome: efeito} que devem estar valendo agora."""
        cfg, virtual, efeitos = self.motor.cfg, self.motor.virtual, {}
        if cfg["mola"]:
            efeitos["mola"] = mola(cfg)
        if cfg["vibracao"]:
            if virtual:
                virtual.ouvir_vibracao()
            efeitos["onda"] = onda(virtual.motores if virtual else (0, 0), cfg["vibracao"])
        return efeitos

    def passo(self):
        querem = self._querem()
        aparelho = self.motor.volante.aparelho
        if not querem or not self.motor.dirigindo or aparelho != self._aparelho:
            self._fechar()
            if not querem or aparelho != self._aparelho:
                self.estado, self._aparelho, self._proxima = "", aparelho, 0.0
        if not querem or not self.motor.dirigindo:
            return
        try:
            if self._volante is None:
                if self._relogio() < self._proxima:
                    return
                self._volante = self._abrir(aparelho, self._janela)
            for nome in self._ultimo.keys() - querem.keys():
                del self._ultimo[nome]
                self._volante.parar(nome)
            for nome, dados in querem.items():
                if self._ultimo.get(nome) != bytes(dados):
                    self._volante.aplicar(nome, dados)
                    self._ultimo[nome] = bytes(dados)
            self.estado = "forca_ok"
        except (SemForca, OSError) as e:
            self._fechar()
            self._proxima = self._relogio() + self.TENTAR
            self.estado = "forca_sem" if isinstance(e, SemForca) else "forca_ocupado"
