"""Desenha icone.ico (um volante). Só precisa rodar de novo se o desenho mudar: pip install pillow."""
from pathlib import Path

from PIL import Image, ImageDraw

N = 1024
imagem = Image.new("RGBA", (N, N), (0, 0, 0, 0))
d = ImageDraw.Draw(imagem)
AZUL, ESCURO = "#2563eb", "#111827"
d.rounded_rectangle((0, 0, N - 1, N - 1), 220, fill=AZUL)
d.ellipse((130, 130, N - 130, N - 130), outline="white", width=110)
d.rectangle((190, 470, N - 190, 580), fill="white")
d.rectangle((457, 540, 567, N - 190), fill="white")
d.ellipse((392, 392, N - 392, N - 392), fill="white")
d.ellipse((457, 457, N - 457, N - 457), fill=ESCURO)
imagem.save(Path(__file__).with_name("icone.ico"),
            sizes=[(t, t) for t in (16, 24, 32, 48, 64, 128, 256)])
