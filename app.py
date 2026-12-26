"""Virtual Wheel: usa um volante de PC como um controle de Xbox em qualquer jogo."""
import copy
import os
import re
import sys
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

import dispositivos as disp
import tema
import volantes
from compartilhar import exportar, importar, limpar_nome
from idiomas import IDIOMAS, ordinal, traduzir
from mapeamento import (BOTOES_XBOX, CONFIG_PADRAO, MAX_MARCHAS, MIN_MARCHAS, calibrar_pedal,
                        embreagem_pisada, limite, limites, marchas, posicao_alavanca, pressao,
                        usa_embreagem)
from motor import Motor
from overlay import AMARELO, BRANCO, CANTOS, Overlay
from overlay import VERMELHO as VERMELHO_CLARO
from painel import Painel
from presets import CHAVES, Presets, gravar_json, ler_json, liberar_botao, migrar
from tema import AZUL, CINZA, FONTE, VERDE, VERMELHO
from versao import VERSAO


def pasta_dados():
    """Onde ficam os ajustes: a pasta do projeto ou, no .exe, a do usuário no Windows."""
    if not getattr(sys, "frozen", False):
        return Path(__file__).parent
    ao_lado = Path(sys.executable).parent
    if (ao_lado / "config.json").exists():  # modo portátil
        return ao_lado
    pasta = Path(os.environ["APPDATA"]) / "Virtual Wheel"
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


# No .exe, os arquivos do app ficam em uma pasta temporária que o PyInstaller cria.
ICONE = Path(getattr(sys, "_MEIPASS", Path(__file__).parent / "empacotar")) / "icone.ico"
ARQUIVO = pasta_dados() / "config.json"
ARQUIVO_PRESETS = pasta_dados() / "presets.json"
URL_DRIVER = "https://github.com/nefarius/ViGEmBus/releases/latest"
PEDAIS = ("acelerador", "freio", "embreagem")


def carregar_config():
    cfg = copy.deepcopy(CONFIG_PADRAO)
    salvo = migrar(ler_json(ARQUIVO))
    if salvo:  # até a versão 1.0 só existia o G920
        salvo.setdefault("aparelho", volantes.G920)
    cfg.update({k: v for k, v in salvo.items() if k in cfg})
    if cfg["idioma"] not in IDIOMAS:
        cfg["idioma"] = disp.idioma_do_windows()
    return cfg


def salvar_config(cfg):
    gravar_json(ARQUIVO, cfg)


class App(tk.Tk):
    def __init__(self, motor=None):
        super().__init__()
        self.title("Virtual Wheel")
        self.resizable(False, False)
        if ICONE.exists():
            self.iconbitmap(default=str(ICONE))
        self.withdraw()  # só aparece pronta, para a barra de título já nascer escura
        tema.aplicar(self)
        self._logo = tema.logo(ICONE, 48)
        self._na_tela = {}
        self.cfg = motor.cfg if motor else carregar_config()
        self.motor = motor or Motor(self.cfg)
        self.presets = Presets(ARQUIVO_PRESETS)
        self.aprendendo = None
        self._ja_apertados = set()
        self.overlay = Overlay(self)
        self._nome_em_cache = "", ""
        self._mostrar_ate = 0.0  # o overlay aparece um pouco ao ser ligado, para ver onde fica
        self._montar_tela()
        self.update_idletasks()
        disp.barra_escura(self.winfo_id())
        self.deiconify()
        self._cambio_salvo = self.cfg["cambio_manual"]
        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.motor.iniciar()
        self._atualizar()
        self._procurar_controles()
        self.after(1500, self._checar_driver)

    # ------------------------------------------------------------ tela

    def t(self, chave, **valores):
        return traduzir(self.cfg["idioma"], chave, **valores)

    def _nome_marcha(self, marcha):
        if marcha == "R":
            return self.t("re", ordinal=ordinal(self.cfg["idioma"], self.cfg["num_marchas"]))
        return ordinal(self.cfg["idioma"], int(marcha))

    def _nome_botao(self, nome):
        return self.t(f"dir_{nome}") if nome in ("Cima", "Baixo", "Esquerda", "Direita") else nome

    def _montar_tela(self):
        self.b_botoes = {}
        self._na_tela.clear()
        self._barra_presets()
        self._rodape()
        self.abas = abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True, padx=14, pady=(8, 0))
        self._aba_dirigir(abas)
        self._aba_ajustes(abas)
        self._aba_cambio(abas)
        self._aba_botoes(abas)
        self._mostrar_botoes()

    def _rodape(self):
        f = ttk.Frame(self)
        f.pack(side="bottom", fill="x", padx=14, pady=(0, 12))
        nomes = list(IDIOMAS.values())
        self.c_idioma = ttk.Combobox(f, state="readonly", width=11, values=nomes)
        self.c_idioma.set(IDIOMAS[self.cfg["idioma"]])
        self.c_idioma.pack(side="left")
        self.c_idioma.bind("<<ComboboxSelected>>", lambda _e: self._mudar(
            "idioma", list(IDIOMAS)[nomes.index(self.c_idioma.get())]))
        ttk.Label(f, text=f"v{VERSAO}", foreground=CINZA).pack(side="right")

    def _barra_presets(self):
        topo = ttk.Frame(self)
        topo.pack(fill="x", padx=14, pady=(14, 0))
        if self._logo:
            ttk.Label(topo, image=self._logo).pack(side="left", padx=(0, 12))
        f = ttk.Frame(topo)
        f.pack(fill="x")
        ttk.Label(f, text=self.t("preset")).pack(side="left")
        self.c_preset = ttk.Combobox(f, state="readonly", height=14)
        self.c_preset.pack(side="left", padx=(8, 0), fill="x", expand=True)
        self.c_preset.bind("<<ComboboxSelected>>", lambda _e: self._trocar_preset())
        f = ttk.Frame(topo)
        f.pack(fill="x", pady=(6, 0))
        for chave, acao in (("salvar", self._salvar_preset), ("salvar_como", self._salvar_como),
                            ("apagar", self._apagar_preset), ("importar", self._importar_preset),
                            ("exportar", self._exportar_preset)):
            ttk.Button(f, text=self.t(chave), command=acao).pack(side="left", padx=(0, 4))
        self.l_preset = ttk.Label(self, foreground=CINZA)
        self.l_preset.pack(anchor="w", padx=(74 if self._logo else 14, 14), pady=(4, 0))
        self._mostrar_presets()

    def _aba_dirigir(self, abas):
        f = ttk.Frame(abas, padding=(0, 10))
        abas.add(f, text=self.t("aba_dirigir"))
        self.l_volante = tk.Label(f, anchor="w", font=(FONTE, 10))
        self.l_driver = tk.Label(f, anchor="w", font=(FONTE, 10))
        self.l_controle = tk.Label(f, anchor="w", font=(FONTE, 10))
        for rotulo in (self.l_volante, self.l_driver, self.l_controle):
            rotulo.pack(fill="x")
        self.b_driver = ttk.Button(f, text=self.t("abrir_driver"),
                                   command=lambda: webbrowser.open(URL_DRIVER))
        self.b_modo = ttk.Button(f, command=self._alternar)
        self.b_modo.pack(fill="x", pady=(12, 6))
        self.l_atalho = ttk.Label(f, foreground=CINZA)
        self.l_atalho.pack()
        self.l_cambio = ttk.Label(f, foreground=CINZA)
        self.l_cambio.pack()

        quadro = ttk.Frame(f)
        quadro.pack(pady=(12, 0))
        self.painel = Painel(quadro, {p: self.t(p) for p in PEDAIS})
        self.painel.grid(row=0, column=0, columnspan=4)
        for coluna, largura in enumerate(Painel.COLUNAS):
            quadro.columnconfigure(coluna, minsize=largura)
        ttk.Button(quadro, text=self.t("marcar_centro"), command=self._centralizar).grid(
            row=1, column=0, pady=(8, 0))
        self.b_calibrar = {}
        for coluna, chave in enumerate(PEDAIS, 1):
            b = self.b_calibrar[chave] = ttk.Button(quadro, command=lambda c=chave: self._calibrar(c))
            b.grid(row=1, column=coluna, sticky="ew", padx=3, pady=(8, 0))
        self.l_aviso = tk.Label(f, justify="left", anchor="nw", wraplength=500, height=3, font=(FONTE, 9))
        self.l_aviso.pack(fill="x", pady=(12, 0))

    def _aba_ajustes(self, abas):
        f = ttk.Frame(abas, padding=(0, 10))
        abas.add(f, text=self.t("aba_ajustes"))
        linha = ttk.Frame(f)
        linha.pack(fill="x", pady=(0, 10))
        ttk.Label(linha, text=self.t("volante_usado")).pack(side="left")
        self.c_volante = ttk.Combobox(linha, state="readonly", width=40, postcommand=self._listar_volantes)
        self.c_volante.pack(side="right")
        self.c_volante.bind("<<ComboboxSelected>>", lambda _e: self._mudar(
            "volante", self._volantes[self.c_volante.current()]))
        self.c_volante.set(self._nome_volante(self.cfg["volante"]))
        self._ajuste(f, "graus_total", 90, 1080, 10, "{:.0f}°")
        self._ajuste(f, "graus_ghub", 40, 1080, 10, "{:.0f}°")
        self._ajuste(f, "zona_morta_jogo", 0, 40, 1, "{:.0f}%")
        self._ajuste(f, "curva", 1.0, 2.5, 0.1, "{:.1f}")
        self.v_juntar = tk.BooleanVar(value=self.cfg["juntar_controle"])
        ttk.Checkbutton(f, text=self.t("juntar"), variable=self.v_juntar,
                        command=lambda: self._gravar("juntar_controle", self.v_juntar.get())
                        ).pack(anchor="w", pady=(8, 0))
        ttk.Label(f, text=self.t("juntar_dica"),
                  foreground=CINZA).pack(anchor="w")
        linha = ttk.Frame(f)
        linha.pack(anchor="w", pady=(12, 0))
        self.v_overlay = tk.BooleanVar(value=self.cfg["overlay"])
        ttk.Checkbutton(linha, text=self.t("overlay"), variable=self.v_overlay,
                        command=lambda: self._mudar_overlay("overlay", self.v_overlay.get())
                        ).pack(side="left")
        self.c_canto = ttk.Combobox(linha, state="readonly", width=20,
                                    values=[self.t(f"canto_{c}") for c in CANTOS])
        self.c_canto.set(self.t(f"canto_{self.cfg['overlay_canto']}"))
        self.c_canto.pack(side="left", padx=8)
        self.c_canto.bind("<<ComboboxSelected>>", lambda _e: self._mudar_overlay(
            "overlay_canto", CANTOS[self.c_canto.current()]))
        ttk.Label(f, text=self.t("overlay_dica"), foreground=CINZA).pack(anchor="w")

    def _nome_volante(self, aparelho):
        if not aparelho:
            return self.t("volante_auto")
        return volantes.nome(aparelho) or disp.nome_no_windows(aparelho)

    def _listar_volantes(self):
        ligados = self.motor.volante.listar()
        escolhido = self.cfg["volante"]
        self._volantes = ["", *ligados, *([escolhido] if escolhido and escolhido not in ligados else [])]
        self.c_volante.config(values=[self._nome_volante(v) for v in self._volantes])

    def _ajuste(self, pai, chave, minimo, maximo, passo, formato):
        linha = ttk.Frame(pai)
        linha.pack(fill="x")
        ttk.Label(linha, text=self.t(chave)).pack(side="left")
        valor = ttk.Label(linha, text=formato.format(self.cfg[chave]))
        valor.pack(side="right")

        def mudou(texto):
            v = round(round(float(texto) / passo) * passo, 2)
            valor.config(text=formato.format(v))
            self.cfg[chave] = v

        escala = ttk.Scale(pai, from_=minimo, to=maximo, value=self.cfg[chave], command=mudou)
        escala.pack(fill="x")
        escala.bind("<ButtonRelease-1>", lambda _e: salvar_config(self.cfg))
        escala.bind("<KeyRelease>", lambda _e: salvar_config(self.cfg))
        ttk.Label(pai, text=self.t(f"{chave}_dica"), foreground=CINZA).pack(anchor="w", pady=(0, 8))

    def _aba_cambio(self, abas):
        f = ttk.Frame(abas, padding=(0, 10))
        abas.add(f, text=self.t("aba_cambio"))
        self.v_cambio = tk.BooleanVar(value=self.cfg["cambio_manual"])
        ttk.Checkbutton(f, text=self.t("cambio_manual"), variable=self.v_cambio,
                        command=lambda: self.cfg.update(cambio_manual=self.v_cambio.get())
                        ).pack(anchor="w")
        self.v_embreagem = tk.BooleanVar(value=self.cfg["cambio_embreagem"])
        ttk.Checkbutton(f, text=self.t("cambio_embreagem"),
                        variable=self.v_embreagem,
                        command=lambda: self._gravar("cambio_embreagem", self.v_embreagem.get())
                        ).pack(anchor="w")
        linha = ttk.Frame(f)
        linha.pack(anchor="w", pady=(4, 0))
        ttk.Label(linha, text=self.t("num_marchas")).pack(side="left")
        self.c_num = ttk.Combobox(linha, state="readonly", width=4,
                                  values=list(range(MIN_MARCHAS, MAX_MARCHAS + 1)))
        self.c_num.set(self.cfg["num_marchas"])
        self.c_num.pack(side="left", padx=8)
        self.c_num.bind("<<ComboboxSelected>>",
                        lambda _e: self._mudar("num_marchas", int(self.c_num.get())))
        self.l_marcha = tk.Label(f, font=(FONTE, 14, "bold"), anchor="w")
        self.l_marcha.pack(fill="x", pady=(6, 0))
        self.l_embreagem = tk.Label(f, font=(FONTE, 9), anchor="w")
        self.l_embreagem.pack(fill="x", pady=(0, 8))

        tabela = ttk.Frame(f)
        tabela.pack(fill="x")
        for coluna, titulo in enumerate(("col_marcha", "col_posicao", "col_limite")):
            ttk.Label(tabela, text=self.t(titulo), foreground=CINZA).grid(
                row=0, column=coluna, sticky="w", padx=(0, 12))
        for i, marcha in enumerate(marchas(self.cfg)):
            ttk.Label(tabela, text=self._nome_marcha(marcha)).grid(
                row=i + 1, column=0, sticky="w", padx=(0, 12))
            self._botao_aprender(tabela, f"posicao {i}", i + 1, 1)
            self._limite(tabela, i)
        ttk.Label(f, foreground=CINZA, wraplength=505, justify="left",
                  text=self.t("cambio_dica")).pack(anchor="w", pady=10)

        self._ajuste(f, "tempo_neutro", 0.3, 3.0, 0.1, "{:.1f} s")

        extra = ttk.Frame(f)
        extra.pack(anchor="w")
        ttk.Label(extra, text=self.t("cambio_tecla")).grid(row=0, column=0, sticky="w")
        self._lista(extra, 0, "tecla_cambio", ["", *disp.TECLAS])
        ttk.Label(extra, text=self.t("cambio_botao")).grid(row=1, column=0, sticky="w")
        self._botao_aprender(extra, "(cambio)", 1, 1)

    def _limite(self, pai, i):
        quadro = ttk.Frame(pai)
        quadro.grid(row=i + 1, column=2, sticky="w")
        valores = limites(self.cfg)
        valor = ttk.Label(quadro, width=5, text=f"{valores[i]}%")

        def mudou(texto):
            v = round(float(texto) / 5) * 5
            valor.config(text=f"{v}%")
            valores[i] = v

        escala = ttk.Scale(quadro, from_=5, to=100, length=230, value=valores[i],
                           command=mudou)
        escala.pack(side="left", padx=(0, 6))
        valor.pack(side="left")
        escala.bind("<ButtonRelease-1>", lambda _e: salvar_config(self.cfg))
        escala.bind("<KeyRelease>", lambda _e: salvar_config(self.cfg))

    def _botao_aprender(self, pai, nome, linha, coluna):
        b = ttk.Button(pai, width=16, command=lambda: self._aprender(nome))
        b.grid(row=linha, column=coluna, padx=(8 if nome == "(cambio)" else 0, 16), pady=2)
        b.bind("<Button-3>", lambda _e: self._definir_botao(nome, None))
        self.b_botoes[nome] = b

    def _aba_botoes(self, abas):
        f = ttk.Frame(abas, padding=(0, 10))
        abas.add(f, text=self.t("aba_botoes"))
        self.l_apertado = ttk.Label(f)
        self.l_apertado.grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 8))
        nomes = ["(alternar)", *BOTOES_XBOX]
        for n, nome in enumerate(nomes):
            linha, coluna = n // 2 + 1, n % 2 * 2
            rotulo = self.t("liga_volante") if nome == "(alternar)" else self._nome_botao(nome)
            ttk.Label(f, text=rotulo).grid(row=linha, column=coluna, sticky="w", padx=(0, 8))
            self._botao_aprender(f, nome, linha, coluna + 1)
        ttk.Label(f, foreground=CINZA, wraplength=505,
                  text=self.t("botoes_dica")).grid(
            row=20, column=0, columnspan=6, sticky="w", pady=8)

        extra = ttk.Frame(f)
        extra.grid(row=21, column=0, columnspan=6, sticky="w")
        ttk.Label(extra, text=self.t("volante_tecla")).grid(row=0, column=0, sticky="w")
        self._lista(extra, 0, "tecla_alternar", ["", *disp.TECLAS])
        ttk.Label(extra, text=self.t("embreagem_aperta")).grid(row=1, column=0, sticky="w")
        self._lista(extra, 1, "embreagem_vira", ["", *BOTOES_XBOX])

    def _lista(self, pai, linha, chave, opcoes):
        c = ttk.Combobox(pai, values=[self._nome_botao(o) for o in opcoes], state="readonly", width=12)
        c.set(self._nome_botao(self.cfg[chave]))
        c.bind("<<ComboboxSelected>>", lambda _e: self._escolher(chave, opcoes[c.current()]))
        c.grid(row=linha, column=1, padx=8, pady=2, sticky="w")

    # ------------------------------------------------------------ ações

    def _gravar(self, chave, valor):
        self.cfg[chave] = valor
        salvar_config(self.cfg)

    def _mudar_overlay(self, chave, valor):
        self._gravar(chave, valor)
        self._mostrar_ate = time.monotonic() + 3

    def _escolher(self, chave, valor):
        teclas = ("tecla_alternar", "tecla_cambio")
        if chave in teclas:  # a mesma tecla não pode fazer as duas coisas
            outra = teclas[chave == teclas[0]]
            if valor and self.cfg[outra] == valor:
                self.cfg[outra] = ""
        self._mudar(chave, valor)

    def _mudar(self, chave, valor):
        """Grava um ajuste que muda outras partes da tela."""
        self._gravar(chave, valor)
        self.after_idle(self._recarregar)  # não dá para destruir a lista dentro do evento dela

    def _recarregar(self):
        """Refaz a tela inteira com os ajustes atuais, na mesma aba."""
        self.aprendendo, self.motor.pausado = None, False
        aba = self.abas.index("current")
        for w in self.winfo_children():
            if w is not self.overlay:
                w.destroy()
        self._montar_tela()
        self.abas.select(aba)

    # ------------------------------------------------------------ presets

    def _mostrar_presets(self):
        self.c_preset.config(values=self.presets.todos(self.cfg["aparelho"]))
        if self.presets.obter(self.cfg["preset_ativo"]) is None:
            self.cfg["preset_ativo"] = ""
        self.c_preset.set(self.cfg["preset_ativo"])

    def _trocar_preset(self):
        novo, atual = self.c_preset.get(), self.cfg["preset_ativo"]
        if self.presets.alterado(atual, self.cfg) and not messagebox.askyesno(
                self.t("trocar_titulo"), self.t("trocar_pergunta", nome=novo), parent=self):
            return self._mostrar_presets()
        self.presets.aplicar(novo, self.cfg)
        self._mudar("preset_ativo", novo)

    def _guardar_preset(self, nome):
        self.presets.salvar(nome, self.cfg)
        self._gravar("preset_ativo", nome)
        self._mostrar_presets()

    def _salvar_preset(self):
        nome = self.cfg["preset_ativo"]
        if nome and not self.presets.de_fabrica(nome):
            self._guardar_preset(nome)
        else:
            self._salvar_como()

    def _salvar_como(self):
        nome = limpar_nome(simpledialog.askstring(self.t("salvar_titulo"), self.t("salvar_nome"),
                                                  parent=self) or "")
        if not nome:
            return
        if nome in self.presets.nomes() and not messagebox.askyesno(
                self.t("salvar_titulo"), self.t("salvar_existe", nome=nome), parent=self):
            return
        self._guardar_preset(nome)

    def _apagar_preset(self):
        nome = self.cfg["preset_ativo"]
        if self.presets.de_fabrica(nome):
            messagebox.showinfo(self.t("apagar_titulo"), self.t("fabrica_fixo"), parent=self)
        elif nome and messagebox.askyesno(
                self.t("apagar_titulo"), self.t("apagar_pergunta", nome=nome), parent=self):
            self.presets.apagar(nome)
            self._gravar("preset_ativo", "")
            self._mostrar_presets()

    def _importar_preset(self):
        caminho = filedialog.askopenfilename(
            parent=self, title=self.t("importar"), filetypes=[(self.t("preset"), "*.json")])
        if not caminho:
            return
        try:
            nome, preset = importar(Path(caminho))
        except (ValueError, OSError) as e:
            messagebox.showerror(self.t("importar"),
                                 self.t("importar_erro", motivo=self.t(str(e))), parent=self)
            return
        nome = self.presets.nome_livre(nome)
        self.presets.guardar(nome, preset)
        self._mostrar_presets()
        self.c_preset.set(nome)
        self._trocar_preset()

    def _exportar_preset(self):
        """Grava em um arquivo os ajustes que estão valendo agora."""
        nome = limpar_nome(self.cfg["preset_ativo"]) or "Preset"
        caminho = filedialog.asksaveasfilename(
            parent=self, title=self.t("exportar"), filetypes=[(self.t("preset"), "*.json")],
            defaultextension=".json", initialfile=re.sub(r'[<>:"/\\|?*]', "_", nome) + ".json")
        if not caminho:
            return
        try:
            exportar(Path(caminho), nome, {**{k: self.cfg[k] for k in CHAVES},
                                           "volante": self.cfg["aparelho"]})
        except OSError as e:
            messagebox.showerror(self.t("exportar"), self.t("exportar_erro", motivo=e), parent=self)

    # ------------------------------------------------------------ calibração e botões

    def _alternar(self):
        self.motor.ligado = not self.motor.ligado

    def _avisar(self, texto, cor=CINZA):
        self.l_aviso.config(text=texto, fg=cor)

    def _centralizar(self):
        leitura = self.motor.leitura
        if not leitura:
            return self._avisar(self.t("mexa_primeiro"), VERMELHO)
        x = leitura.eixos["x"]
        if abs(x - 32767) > 8000:
            return self._avisar(self.t("muito_virado"), VERMELHO)
        self._gravar("centro", x)
        self._avisar(self.t("centro_ok"), VERDE)

    def _calibrar(self, chave):
        if self.motor.amostras is not None:
            return
        self.motor.amostras = []
        self._contar(chave, 5)

    def _contar(self, chave, segundos):
        pedal = self.t(chave)
        if segundos:
            self._avisar(self.t("calibrar_instrucao", pedal=pedal, s=segundos), AZUL)
            self.after(1000, self._contar, chave, segundos - 1)
            return
        cal = calibrar_pedal(self.motor.amostras)
        self.motor.amostras = None
        if cal is None:
            return self._avisar(self.t("calibrar_falhou", pedal=pedal), VERMELHO)
        repetido = [n for n, c in self.cfg["pedais"].items() if n != chave and c == cal]
        self.cfg["pedais"][chave] = cal
        salvar_config(self.cfg)
        if repetido:
            return self._avisar(self.t("calibrar_repetido", pedal=pedal, outro=self.t(repetido[0])),
                                VERMELHO)
        self._avisar(self.t("calibrar_ok", pedal=pedal), VERDE)

    def _aprender(self, nome):
        self.aprendendo = nome if self.aprendendo != nome else None
        self._ja_apertados = self._apertados()
        self.motor.pausado = self.aprendendo is not None
        self._mostrar_botoes()

    def _onde_fica(self, nome):
        """Dicionário (ou lista) e chave onde está guardado o botão de cada função."""
        if nome == "(alternar)":
            return self.cfg, "botao_alternar"
        if nome == "(cambio)":
            return self.cfg, "botao_cambio"
        if nome.startswith("posicao "):
            return self.cfg["posicoes"], int(nome.split()[1])
        return self.cfg["botoes"], nome

    def _definir_botao(self, nome, indice):
        if indice is not None:  # o botão sai da função que tinha antes
            liberar_botao(self.cfg, indice)
            self.cfg["posicoes"] = [None if i == indice else i for i in self.cfg["posicoes"]]
        onde, chave = self._onde_fica(nome)
        onde[chave] = indice
        salvar_config(self.cfg)
        self.aprendendo = None
        self.motor.pausado = False
        self._mostrar_botoes()

    def _mostrar_botoes(self):
        for nome, b in self.b_botoes.items():
            onde, chave = self._onde_fica(nome)
            i = onde.get(chave) if isinstance(onde, dict) else onde[chave]
            espera = "engate_agora" if nome.startswith("posicao ") else "aperte_agora"
            b.config(text=self.t(espera) if nome == self.aprendendo
                     else "-" if i is None else self.t("botao", n=i + 1),
                     style="Aprendendo.TButton" if nome == self.aprendendo else "TButton")

    # ------------------------------------------------------------ atualização

    def _procurar_controles(self):
        self.motor.procurar_controles()
        self.after(1000, self._procurar_controles)

    def _checar_driver(self):
        """Uma vez ao abrir: se falta o ViGEmBus, oferece a página oficial dele."""
        if self.motor.sem_driver and not self.motor.driver_parado and messagebox.askyesno(
                self.t("virtual_driver"), self.t("driver_pergunta"), parent=self):
            webbrowser.open(URL_DRIVER)

    def _novo_aparelho(self, aparelho):
        """Conectaram outro volante: carrega os botões, as marchas e a calibração dele."""
        inedito = volantes.trocar_aparelho(self.cfg, aparelho)
        salvar_config(self.cfg)
        self._recarregar()
        if inedito:
            pronto = self.cfg["botoes"]["A"] is not None
            self._avisar(self.t("volante_novo" if pronto else "volante_novo_ensinar",
                                nome=self._nome_volante(aparelho)), AZUL)

    def _atualizar(self):
        m = self.motor
        if m.volante.aparelho and m.volante.aparelho != self.cfg["aparelho"]:
            self._novo_aparelho(m.volante.aparelho)
        if m.leitura:
            self._estado(self.l_volante, "volante_ok", VERDE, nome=self._nome_atual())
        elif m.volante.conectado:
            self._estado(self.l_volante, "volante_mexa", AZUL)
        elif m.volante.caiu:
            self._estado(self.l_volante, "volante_voltando", VERMELHO)
        else:
            self._estado(self.l_volante, "volante_falta", VERMELHO)

        if m.virtual:
            self._estado(self.l_driver, "virtual_ok", VERDE)
            self.b_driver.pack_forget()
        elif m.sem_driver:
            self._estado(self.l_driver, "virtual_parado" if m.driver_parado else "virtual_driver", VERMELHO)
            self.b_driver.pack(after=self.l_controle, anchor="w", pady=(4, 0))
        elif m.erro:
            self._estado(self.l_driver, "virtual_erro", VERMELHO, erro=self.t(m.erro))
        else:
            self._estado(self.l_driver, "virtual_criando", CINZA)

        if not m.controles:
            self._estado(self.l_controle, "fisico_nenhum", CINZA)
        elif m.indice_virtual is not None and m.controles[0] < m.indice_virtual:
            self._estado(self.l_controle, "fisico_antes", VERMELHO)
        else:
            self._estado(self.l_controle, "fisico_ok", VERDE)

        self._por(self.b_modo, text=self.t("ligado" if m.ligado else "desligado"),
                  style="Ligado.TButton" if m.ligado else "Desligado.TButton")
        tecla, botao = self.cfg["tecla_alternar"], self.cfg["botao_alternar"]
        opcoes = [self.t("atalho_tecla", tecla=tecla)] if tecla else []
        if botao is not None:
            opcoes.append(self.t("atalho_botao", n=botao + 1))
        self._por(self.l_atalho,
                  text=self.t("atalho", opcoes=self.t("ou").join(opcoes) or self.t("nenhum")))

        self._mostrar_cambio(m.leitura)
        self._mostrar_overlay()
        ativo = self.cfg["preset_ativo"]
        self._por(self.l_preset, text=self.t("nao_salvo") if self.presets.alterado(ativo, self.cfg)
                  else "" if self.presets.do_volante_em_uso(ativo, self.cfg)
                  else self.t("preset_outro_volante"))
        self._desenhar(m.leitura)
        self._tratar_botoes()
        self.after(33, self._atualizar)

    def _nome_atual(self):
        aparelho = self.cfg["aparelho"]
        if self._nome_em_cache[0] != aparelho:  # o nome pode vir do registro do Windows
            self._nome_em_cache = aparelho, self._nome_volante(aparelho)
        return self._nome_em_cache[1]

    def _mostrar_overlay(self):
        m, texto = self.motor, None
        if self.cfg["overlay"] and m.ligado and self.cfg["cambio_manual"]:
            if m.leitura:
                recusada = m.cambio.recusada
                texto, cor = recusada or m.cambio.marcha or "N", VERMELHO_CLARO if recusada else BRANCO
            elif m.volante.caiu:
                texto, cor = "!", AMARELO
        if texto is None and self.cfg["overlay"] and time.monotonic() < self._mostrar_ate:
            texto, cor = "N", BRANCO
        if texto:
            self.overlay.mostrar(texto, cor, self.cfg["overlay_canto"])
        else:
            self.overlay.esconder()

    def _estado(self, rotulo, chave, cor, **valores):
        self._por(rotulo, text="● " + self.t(chave, **valores), fg=cor)

    def _por(self, controle, **opcoes):
        """Só mexe no que mudou, porque a tela é conferida 30 vezes por segundo."""
        if self._na_tela.get(controle) != opcoes:
            self._na_tela[controle] = opcoes
            controle.config(**opcoes)

    def _mostrar_cambio(self, leitura):
        manual = self.cfg["cambio_manual"]
        if manual != self._cambio_salvo:  # mudou na tela, por tecla ou por preset
            self._cambio_salvo = manual
            self.v_cambio.set(manual)
            salvar_config(self.cfg)
        marcha, recusada = self.motor.cambio.marcha, self.motor.cambio.recusada
        if not manual:
            texto, cor = self.t("cambio_desligado"), CINZA
        elif recusada:
            texto, cor = self.t("nao_entrou", marcha=self._nome_marcha(recusada)), VERMELHO
        elif marcha:
            texto, cor = self.t("marcha_limite", marcha=self._nome_marcha(marcha),
                                limite=limite(self.cfg, marcha)), VERDE
        else:
            texto, cor = self.t("ponto_morto"), CINZA
        self._por(self.l_marcha, text=texto, fg=cor)
        aviso, cor = (self.t("recusada_aviso"), VERMELHO) if recusada \
            else self._aviso_embreagem(leitura, marcha)
        self._por(self.l_embreagem, text=aviso, fg=cor)
        tecla = self.cfg["tecla_cambio"]
        self._por(self.l_cambio, text=(self.t("cambio_estado", estado=texto) if manual
                                       else self.t("cambio_automatico"))
                  + (f" ({self.t('atalho_tecla', tecla=tecla)})" if tecla else ""))

    def _aviso_embreagem(self, leitura, marcha):
        if self.cfg["cambio_manual"] and None in self.cfg["posicoes"][:self.cfg["num_marchas"]]:
            return self.t("posicoes_faltando"), VERMELHO
        if not (self.cfg["cambio_manual"] and self.cfg["cambio_embreagem"]):
            return "", CINZA
        if not usa_embreagem(self.cfg):
            return self.t("embreagem_calibre"), VERMELHO
        if not leitura:
            return "", CINZA
        if embreagem_pisada(leitura, self.cfg):
            return self.t("embreagem_pode"), VERDE
        alavanca = posicao_alavanca(leitura, self.cfg)
        if alavanca == marcha:
            return "", CINZA
        if alavanca is None:
            return self.t("embreagem_pise_neutro"), VERMELHO
        return self.t("embreagem_pise", marcha=self._nome_marcha(alavanca)), VERMELHO

    def _desenhar(self, leitura):
        if self.painel.winfo_viewable():  # em outra aba ou minimizado, não gasta processador à toa
            x = (leitura.eixos["x"] - self.cfg["centro"]) / 32767 if leitura else 0
            self.painel.mostrar(x * self.cfg["graus_ghub"] / 2,
                                {p: pressao(leitura, p, self.cfg) if leitura else 0 for p in PEDAIS},
                                self.motor.ligado)
        for chave in PEDAIS:
            self._por(self.b_calibrar[chave],
                      text=self.t("recalibrar" if self.cfg["pedais"][chave] else "calibrar"))

    def _apertados(self):
        leitura = self.motor.leitura
        return {i for i in range(32) if leitura and leitura.botoes >> i & 1}

    def _tratar_botoes(self):
        apertados = self._apertados()
        nomes = ", ".join(self.t("botao", n=i + 1) for i in sorted(apertados))
        self._por(self.l_apertado, text=self.t("apertado", botoes=nomes or self.t("nenhum")))
        if self.aprendendo:
            # Só vale botão apertado agora: a marcha engatada conta como botão seguro o tempo todo.
            novos = apertados - self._ja_apertados
            self._ja_apertados &= apertados
            if novos:
                self._definir_botao(self.aprendendo, min(novos))

    def fechar(self):
        self.motor.encerrar()
        self.destroy()

    def report_callback_exception(self, tipo, valor, tb):
        messagebox.showerror("Virtual Wheel", f"{tipo.__name__}: {valor}")


def main():
    if disp.ja_aberto():
        disp.avisar(traduzir(carregar_config()["idioma"], "ja_aberto"))
    else:
        App().mainloop()


if __name__ == "__main__":
    main()
