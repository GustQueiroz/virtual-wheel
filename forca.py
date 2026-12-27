"""Força no volante de verdade: a vibração do jogo, a mola que puxa para o centro, o peso e o atrito.

Usa o DirectInput, que fala com qualquer volante com force feedback. Ele exige uso exclusivo: enquanto o
app segura o volante, a mola do programa do fabricante para. Por isso ele só é aberto quando precisa.
"""
import ctypes
import math
import threading
import time
from collections import deque
from ctypes import wintypes as w

from dispositivos import _Guid
from mapeamento import desvio_do_centro, giro

FORCAS = ("mola", "peso", "atrito", "vibracao")  # os efeitos, com o nome que têm nos ajustes
MAXIMO = 10000  # escala de força do DirectInput
_PERDEU = {-2147024866, -2147024884}  # 8007001E e 8007000C: outro programa tomou o volante


def _guid(a, b, c, final):
    return _Guid(a, b, c, (ctypes.c_ubyte * 8).from_buffer_copy(bytes.fromhex(final)))


_IID = _guid(0xBF798031, 0x483A, 0x4DA2, "AA995D64ED369700")
_EIXO_X = _guid(0xA36D02E0, 0xC9F3, 0x11CF, "BFC7444553540000")
_EFEITOS = {nome: _guid(0x13541C00 + n, 0x8E33, 0x11D0, "9AD000A0C9A06E35")
            for nome, n in (("vibracao", 0x23), ("mola", 0x27), ("peso", 0x28), ("atrito", 0x2A))}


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


class Reacao(ctypes.Structure):
    """Força que depende do próprio volante: da posição, na mola, ou do movimento, no peso e no atrito."""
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
    """O volante não tem force feedback ou não aceita o efeito pedido."""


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
            _chamar(self._volante, 18, ctypes.pointer(_EFEITOS[nome]), ctypes.pointer(efeito),
                    ctypes.pointer(novo), None)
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


def mola(cfg, giro_real=None, volta=0.0):
    """Mola que puxa para o centro escolhido pelo usuário. volta: de 0 (na ida) a 1 (voltando)."""
    por_grau = MAXIMO / ((giro_real or cfg["graus_ghub"]) / 2)
    centro = desvio_do_centro(cfg) * por_grau
    pedida = cfg["mola"] + max(0, cfg["mola_volta"] - cfg["mola"]) * volta
    # Sem firmeza escolhida, chega na força pedida já na metade do giro.
    firmeza = cfg["mola_firmeza"] or min(100, 2 * pedida)
    forca, dureza = (round(v * cfg["forca_geral"] / 100 * MAXIMO / 100) for v in (pedida, firmeza))
    return Reacao(centro=round(max(-MAXIMO, min(MAXIMO, centro))), direita=dureza, esquerda=dureza,
                  limite_direita=forca, limite_esquerda=forca, folga=round(cfg["centro_neutro"] * por_grau))


def resistencia(intensidade):
    """Peso ou atrito, de 0 a 100: nunca empurra, só segura."""
    forca = round(intensidade / 100 * MAXIMO)
    return Reacao(direita=forca, esquerda=forca, limite_direita=MAXIMO, limite_esquerda=MAXIMO)


class Volta:
    """Percebe, só pelo movimento, quando o volante está voltando para o centro.

    O cuidado é com o embalo: ele leva o volante um pouco para o outro lado. Se a mola já enfraquecesse ali,
    cada passada iria mais longe que a anterior e o volante balançaria sozinho. Por isso, depois do centro,
    ela só enfraquece onde ou quando o movimento não tem como ser só embalo: é a mão que está virando.
    """
    SUBIR, DESCER = 0.08, 0.05  # segundos para a mola ficar forte e para ficar fraca de novo
    PARADO = 0.25    # segundos sem voltar mais nada: a mão segurou, ou já chegou
    ESQUECER = 0.5   # segundos para esquecer até onde a mão foi; ceder devagar não é soltar
    PUXOU = 15       # graus: um limiar maior que isso não pode atrasar a mola leve quando a mão puxa de novo
    RAPIDO = 600     # graus por segundo; daí em diante a mola alivia, para o volante não disparar
    EMBALO = 15      # graus depois do centro que sempre podem ser só embalo
    BALANCO = 1.6, 4  # segundos para três passadas pelo centro serem um balanço: devagar e depressa
    DEPRESSA = 400   # graus por segundo

    def __init__(self):
        self.voltando = False
        self.quanto = 0.0                  # de 0 (mola da ida) a 1 (mola da volta)
        self._lado, self._pico = 0, 0.0    # na ida: para que lado e até onde a mão foi
        self._ultimas = deque(maxlen=4)    # (instante, graus)
        self._passadas = deque(maxlen=3)   # instantes em que cruzou o centro
        self._balanco = 0                  # qual dos tempos de BALANCO vale

    def _comecar(self, distancia, agora):
        self.voltando, self._de, self._perto, self._quando = True, distancia, distancia, agora
        self._descida = []                 # (distância, velocidade) até o centro

    def _segue(self, graus, velocidade, agora, limiar):
        """Quanto a mola da volta ainda vale, de 0 a 1. Com 0, a volta acabou."""
        distancia = graus * self._lado  # negativa depois do centro
        if distancia < self._perto - 0.3:
            self._perto, self._quando = distancia, agora
        if agora - self._quando > self.PARADO:
            return 0
        if distancia >= 0:
            self._descida.append((distancia, velocidade))
            return distancia <= self._perto + min(limiar, self.PUXOU)
        if distancia > self._perto + 0.5:  # o embalo acabou e ele está voltando pelo outro lado
            self._lado = -self._lado
            self._comecar(-distancia, agora)
            return 1
        # No embalo, ele nunca passa por um ponto mais rápido do que passou pelo ponto igual do outro lado.
        antes = max((v for d, v in self._descida if d >= -distancia - 10), default=0)
        if velocidade > 1.1 * antes + 10:
            return 0
        if len(self._passadas) == 3 and agora - self._passadas[0] < self._balanco:
            return 1
        inicio, fim = max(self.EMBALO, self._de / 2), max(self.EMBALO, self._de)
        return 1 if -distancia <= inicio else max(0, (fim + distancia) / (fim - inicio)) if fim > inicio else 0

    def atualizar(self, graus, agora, limiar):
        """graus a partir do centro da mola -> self.quanto. limiar: quantos graus voltar já é soltar."""
        antes, graus_antes = self._ultimas[-1] if self._ultimas else (agora, graus)
        if self._ultimas and agora <= antes:
            return self.quanto
        self._ultimas.append((agora, graus))
        inicio, graus_inicio = self._ultimas[0]
        velocidade = abs(graus - graus_inicio) / (agora - inicio) if agora > inicio else 0
        passou, distancia, lado = agora - antes, abs(graus), -1 if graus < 0 else 1
        if (graus_antes < 0) != (graus < 0):
            self._passadas.append(agora)
            self._balanco = self.BALANCO[velocidade > self.DEPRESSA]
        if not self.voltando:
            if lado != self._lado:
                self._lado, self._pico = lado, distancia
            # Com um limiar grande a volta leva mais tempo, e a lembrança tem que durar até o fim dela.
            esquecer = self.ESQUECER * max(1, limiar / self.PUXOU)
            self._pico = max(distancia, self._pico + (distancia - self._pico) * min(1, passou / esquecer))
            if self._pico - distancia >= limiar:
                self._comecar(distancia, agora)
        alvo = 0
        if self.voltando:
            alvo = self._segue(graus, velocidade, agora, limiar)
            if not alvo:
                self.voltando, self._lado, self._pico = False, lado, distancia
            alvo = min(alvo, max(0, 2 - velocidade / self.RAPIDO))
        passo = passou / (self.SUBIR if alvo > self.quanto else self.DESCER)
        self.quanto += max(-passo, min(passo, alvo - self.quanto))
        return self.quanto


class Forca:
    """Thread que segue o motor: abre o volante quando há força para fazer e solta quando não há."""
    TENTAR = 3  # segundos entre uma tentativa e outra
    TESTE, TREMOR = 10, 1.5  # segundos do teste da tela e da vibração no começo dele

    def __init__(self, motor, janela, abrir=VolanteComForca, relogio=time.perf_counter):
        self.motor, self._janela, self._abrir, self._relogio = motor, janela, abrir, relogio
        self.estado = ""  # "", "forca_ok", "forca_sem" ou "forca_ocupado": chaves de idiomas.py
        self.recusados = ()  # efeitos que este volante não aceitou, enquanto os outros funcionam
        self._testou = -math.inf
        self._volante = None
        self._aparelho = ""
        self._ultimo = {}
        self._volta = Volta()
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
            # A mola que muda na volta tem que reagir na hora em que o volante é solto.
            time.sleep(0.1 if not self._volante else 0.007 if self.motor.cfg["mola_volta"] else 0.015)
        self._fechar()

    def _fechar(self):
        if self._volante:
            self._volante.fechar()
        self._volante, self._ultimo, self.recusados = None, {}, ()

    def testar(self):
        """Liga por alguns segundos as forças escolhidas, com ou sem jogo."""
        self._testou = self._relogio()

    def testando(self):
        return self._relogio() - self._testou < self.TESTE

    def _voltando(self):
        """Quanto usar da mola da volta agora, em passos de 20%: o volante não precisa de mais pedidos."""
        cfg, leitura = self.motor.cfg, self.motor.leitura
        if cfg["mola_volta"] <= cfg["mola"] or not leitura:
            self._volta = Volta()
            return 0
        graus = giro(leitura.eixos["x"], cfg) - cfg["centro_ajuste"]
        return round(self._volta.atualizar(graus, self._relogio(), cfg["mola_volta_graus"]) * 5) / 5

    def _querem(self):
        """{nome: efeito} que devem estar valendo agora."""
        motor, cfg, virtual, efeitos = self.motor, self.motor.cfg, self.motor.virtual, {}
        geral, teste = cfg["forca_geral"] / 100, self.testando()
        if cfg["vibracao"] and virtual:
            virtual.ouvir_vibracao()
        # Antes do primeiro movimento não há leitura; aí só o teste, que foi pedido na tela, vale.
        if not geral or not motor.leitura and not (teste and motor.volante.conectado):
            return efeitos
        if motor.dirigindo or cfg["forca_sempre"] or teste:
            if cfg["mola"] or cfg["mola_volta"]:
                efeitos["mola"] = mola(cfg, motor.giro_real, self._voltando())
            for nome in ("peso", "atrito"):
                if cfg[nome]:
                    efeitos[nome] = resistencia(cfg[nome] * geral)
        if cfg["vibracao"] and (motor.dirigindo or teste):
            motores = (255, 0) if self._relogio() - self._testou < self.TREMOR \
                else virtual.motores if virtual else (0, 0)
            efeitos["vibracao"] = onda(motores, cfg["vibracao"] * geral)
        return efeitos

    def passo(self):
        querem = self._querem()
        aparelho = self.motor.volante.aparelho
        if not querem or aparelho != self._aparelho:
            self._fechar()
            self.estado, self._aparelho, self._proxima = "", aparelho, 0.0
        if not querem:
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
                if nome in self.recusados or self._ultimo.get(nome) == bytes(dados):
                    continue
                try:
                    self._volante.aplicar(nome, dados)
                    self._ultimo[nome] = bytes(dados)
                except SemForca:  # os outros efeitos continuam valendo
                    self.recusados += (nome,)
            if not self._ultimo:
                raise SemForca
            self.estado = "forca_ok"
        except (SemForca, OSError) as e:
            self._fechar()
            self._proxima = self._relogio() + self.TENTAR
            self.estado = "forca_sem" if isinstance(e, SemForca) else "forca_ocupado"
