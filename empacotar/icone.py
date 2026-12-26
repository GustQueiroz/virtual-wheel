"""Gera icone.ico a partir de docs/img/logo.svg. Só precisa rodar de novo se a logo mudar.

Usa o Edge, que já vem no Windows, para desenhar o SVG, e o Pillow: pip install pillow.
"""
import os
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

AQUI = Path(__file__).parent
LOGO = AQUI.parent / "docs" / "img" / "logo.svg"
EDGE = Path(os.environ["ProgramFiles(x86)"]) / "Microsoft" / "Edge" / "Application" / "msedge.exe"
N = 1024


def desenhar(svg):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as pasta:
        pagina, foto = Path(pasta, "logo.html"), Path(pasta, "logo.png")
        pagina.write_text(f'<body style="margin:0"><div style="width:{N}px">{svg}</div>', encoding="utf-8")
        subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
                        "--force-device-scale-factor=1", "--default-background-color=00000000",
                        f"--user-data-dir={pasta}/perfil", f"--window-size={N + 100},{N + 200}",
                        f"--screenshot={foto}", pagina.as_uri()], check=True, capture_output=True, timeout=60)
        return Image.open(foto).convert("RGBA").crop((0, 0, N, N))


logo = LOGO.read_text(encoding="utf-8")
grande = desenhar(logo)
# Em 16 e 24 pixels os botões do controle viram borrão, então saem.
simples = desenhar(re.sub(r'<g id="botoes".*?</g>', "", logo, flags=re.S))
versoes = [(simples if t <= 24 else grande).resize((t, t), Image.LANCZOS)
           for t in (16, 24, 32, 48, 64, 128, 256)]
versoes[-1].save(AQUI / "icone.ico", sizes=[v.size for v in versoes], append_images=versoes[:-1])
