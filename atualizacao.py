"""Descobre se saiu uma versão nova. Usa a internet do próprio Windows, para o .exe não crescer."""
import ctypes
import json
import threading
from ctypes import wintypes as w

from versao import VERSAO

URL_API = "https://api.github.com/repos/GustQueiroz/virtual-wheel/releases/latest"
URL_PAGINA = "https://github.com/GustQueiroz/virtual-wheel/releases/latest"
TAMANHO_MAXIMO = 512 * 1024


def _baixar(url):
    wininet = ctypes.WinDLL("wininet")
    wininet.InternetOpenW.restype = wininet.InternetOpenUrlW.restype = w.LPVOID
    wininet.InternetOpenUrlW.argtypes = [w.LPVOID, w.LPCWSTR, w.LPCWSTR, w.DWORD, w.DWORD, ctypes.c_size_t]
    wininet.InternetReadFile.argtypes = [w.LPVOID, w.LPVOID, w.DWORD, w.LPVOID]
    wininet.InternetCloseHandle.argtypes = [w.LPVOID]
    sessao = wininet.InternetOpenW(f"VirtualWheel/{VERSAO}", 0, None, None, 0)
    # Sem cache, sem cookies, sem janelas e só por conexão segura.
    pagina = wininet.InternetOpenUrlW(sessao, url, None, 0, 0x80000000 | 0x04000000 | 0x80000 | 0x200
                                      | 0x800000, 0)
    try:
        dados, bloco, lidos = b"", ctypes.create_string_buffer(16384), w.DWORD()
        while pagina and wininet.InternetReadFile(pagina, bloco, 16384, ctypes.byref(lidos)) \
                and lidos.value and len(dados) < TAMANHO_MAXIMO:
            dados += bloco.raw[:lidos.value]
        return dados
    finally:
        for aberto in (pagina, sessao):
            if aberto:
                wininet.InternetCloseHandle(aberto)


def _numeros(versao):
    return tuple(int(n) for n in versao.removeprefix("v").split("."))


def versao_nova(baixar=_baixar, atual=VERSAO):
    """Número da versão publicada, se for mais nova que esta. "" se não for ou se não deu para ver."""
    try:
        publicada = json.loads(baixar(URL_API))["tag_name"]
        if _numeros(publicada) > _numeros(atual):
            return ".".join(map(str, _numeros(publicada)))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass  # sem internet ou resposta estranha: não é problema de quem está jogando
    return ""


def procurar(avisar):
    """Procura sem travar a tela e chama avisar(versão), em outra thread, se houver uma nova."""
    def tarefa():
        nova = versao_nova()
        if nova:
            avisar(nova)
    threading.Thread(target=tarefa, daemon=True).start()
