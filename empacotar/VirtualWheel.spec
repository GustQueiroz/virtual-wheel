# Receita do PyInstaller. Use empacotar\construir.bat, que prepara tudo.
import sys
from pathlib import Path

from PyInstaller.utils.win32.versioninfo import (FixedFileInfo, StringFileInfo, StringStruct,
                                                 StringTable, VarFileInfo, VarStruct, VSVersionInfo)

RAIZ = Path(SPECPATH).parent
sys.path.insert(0, str(RAIZ))
from versao import VERSAO

numeros = (*map(int, VERSAO.split(".")), 0)
textos = {"FileDescription": "Virtual Wheel", "ProductName": "Virtual Wheel", "FileVersion": VERSAO,
          "ProductVersion": VERSAO, "OriginalFilename": "VirtualWheel.exe",
          "LegalCopyright": "MIT License, Virtual Wheel contributors"}
detalhes = VSVersionInfo(
    ffi=FixedFileInfo(filevers=numeros, prodvers=numeros),
    kids=[StringFileInfo([StringTable("040904B0", [StringStruct(*t) for t in textos.items()])]),
          VarFileInfo([VarStruct("Translation", [0x409, 1200])])])

icone = str(RAIZ / "empacotar" / "icone.ico")
a = Analysis([str(RAIZ / "app.py")], pathex=[str(RAIZ)], datas=[(icone, ".")],
             excludes=["PIL", "numpy", "ssl", "_ssl", "unittest", "pydoc", "sqlite3", "asyncio"])
exe = EXE(PYZ(a.pure), a.scripts, a.binaries, a.datas, name="VirtualWheel", console=False, upx=False,
          icon=icone, version=detalhes)
