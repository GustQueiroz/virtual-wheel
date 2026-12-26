"""Montagem da tela: a parte de cima, o rodapé e as abas. O que cada botão faz fica em app.py."""
import tkinter as tk
import webbrowser
from tkinter import ttk

import atualizacao
import dispositivos as disp
from componentes import EditorCurva, Rolagem
from idiomas import IDIOMAS, ordinal
from mapeamento import (BOTOES_XBOX, CURVAS, MAX_MARCHAS, MIN_MARCHAS, limites, marchas)
from overlay import CANTOS, ITENS, TEMAS
from painel import Painel
from tema import AZUL, CINZA, FONTE
from versao import VERSAO

URL_DRIVER = "https://github.com/nefarius/ViGEmBus/releases/latest"
PEDAIS = ("acelerador", "freio", "embreagem")
LARGURA_TEXTO = 488  # onde os textos longos quebram, dentro das abas com rolagem


class Abas:
    """Metade da classe App que cria os controles."""

    def _nome_marcha(self, marcha):
        if marcha == "R":
            return self.t("re", ordinal=ordinal(self.cfg["idioma"], self.cfg["num_marchas"]))
        return ordinal(self.cfg["idioma"], int(marcha))

    def _nome_botao(self, nome):
        return self.t(f"dir_{nome}") if nome in ("Cima", "Baixo", "Esquerda", "Direita") else nome

    def _nome_tecla(self, nome):
        return self.t("tecla_espaco") if nome == "Space" else nome

    def _montar_tela(self):
        self.b_botoes, self._vars, self._rolagens, self._a_montar, self._l_forca = {}, {}, {}, {}, []
        self.l_marcha = self.l_embreagem = self.l_apertado = self.editor = None
        self._na_tela.clear()
        self._barra_presets()
        self._rodape()
        self.abas = abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True, padx=14, pady=(8, 0))
        self._aba_dirigir(abas)
        for i, (chave, montar) in enumerate((
                ("aba_ajustes", self._aba_ajustes), ("aba_cambio", self._aba_cambio),
                ("aba_botoes", self._aba_botoes), ("aba_overlay", self._aba_overlay),
                ("aba_extras", self._aba_extras)), 1):
            self._rolagens[i], self._a_montar[i] = Rolagem(abas), montar
            abas.add(self._rolagens[i], text=self.t(chave))
        abas.bind("<<NotebookTabChanged>>", self._abrir_aba)

    def _abrir_aba(self, _evento=None):
        """Monta a aba na primeira vez em que ela aparece: todas juntas deixariam a tela lenta."""
        aba = self.abas.index("current")
        if aba in self._a_montar:
            self._a_montar.pop(aba)(self._rolagens[aba].dentro)
            self._mostrar_botoes()

    def _rodape(self):
        f = ttk.Frame(self)
        f.pack(side="bottom", fill="x", padx=14, pady=(8, 12))
        nomes = list(IDIOMAS.values())
        self.c_idioma = ttk.Combobox(f, state="readonly", width=11, values=nomes)
        self.c_idioma.set(IDIOMAS[self.cfg["idioma"]])
        self.c_idioma.pack(side="left")
        self.c_idioma.bind("<<ComboboxSelected>>", lambda _e: self._mudar(
            "idioma", list(IDIOMAS)[nomes.index(self.c_idioma.get())]))
        ttk.Label(f, text=f"v{VERSAO}", foreground=CINZA).pack(side="right")
        self.l_versao = ttk.Label(f, foreground=AZUL, cursor="hand2")
        self.l_versao.pack(side="right", padx=(0, 10))
        self.l_versao.bind("<Button-1>", lambda _e: self.versao_nova
                           and webbrowser.open(atualizacao.URL_PAGINA))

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

    # ------------------------------------------------------------ peças

    def _titulo(self, pai, chave, folga=14):
        ttk.Label(pai, text=self.t(chave), font=(FONTE, 11, "bold")).pack(anchor="w", pady=(folga, 6))

    def _dica(self, pai, chave, folga=8):
        ttk.Label(pai, text=self.t(chave), foreground=CINZA, wraplength=LARGURA_TEXTO,
                  justify="left").pack(anchor="w", pady=(0, folga))

    def _opcao(self, pai, chave, comando=None):
        """Chave de liga e desliga de um ajuste."""
        v = self._vars[chave] = tk.BooleanVar(value=self.cfg[chave])
        gravar = comando or self._gravar
        ttk.Checkbutton(pai, text=self.t(chave), variable=v,
                        command=lambda: gravar(chave, v.get())).pack(anchor="w")

    def _ajuste(self, pai, chave, minimo, maximo, passo, formato, dica=True, zero=False, ao_mudar=None):
        """Régua de um ajuste. zero: em 0, mostra "desligado" no lugar do número."""
        def texto(v):
            return self.t("em_zero") if zero and v == 0 else formato.format(v)

        linha = ttk.Frame(pai)
        linha.pack(fill="x")
        ttk.Label(linha, text=self.t(chave)).pack(side="left")
        valor = ttk.Label(linha, text=texto(self.cfg[chave]))
        valor.pack(side="right")

        def mudou(posicao):
            v = round(round(float(posicao) / passo) * passo, 2)
            valor.config(text=texto(v))
            self.cfg[chave] = v
            if ao_mudar:
                ao_mudar()

        escala = ttk.Scale(pai, from_=minimo, to=maximo, value=self.cfg[chave], command=mudou)
        escala.pack(fill="x", pady=(0, 0 if dica else 8))
        escala.bind("<ButtonRelease-1>", lambda _e: self._salvar())
        escala.bind("<KeyRelease>", lambda _e: self._salvar())
        if dica:
            self._dica(pai, f"{chave}_dica")

    def _botao_aprender(self, pai, nome, linha, coluna):
        b = ttk.Button(pai, width=16, command=lambda: self._aprender(nome))
        b.grid(row=linha, column=coluna, padx=(8 if nome.startswith("(") and nome != "(alternar)" else 0, 16),
               pady=2)
        b.bind("<Button-3>", lambda _e: self._definir_botao(nome, None))
        self.b_botoes[nome] = b

    def _lista(self, pai, linha, chave, opcoes, nome=None):
        nome = nome or self._nome_botao
        c = ttk.Combobox(pai, values=[nome(o) for o in opcoes], state="readonly", width=12)
        c.set(nome(self.cfg[chave]))
        c.bind("<<ComboboxSelected>>", lambda _e: self._escolher(chave, opcoes[c.current()]))
        c.grid(row=linha, column=1, padx=8, pady=2, sticky="w")

    def _atalho(self, pai, tecla, botao, nome):
        """Duas linhas: a tecla e o botão do volante que fazem a mesma coisa."""
        f = ttk.Frame(pai)
        f.pack(anchor="w")
        ttk.Label(f, text=self.t(tecla)).grid(row=0, column=0, sticky="w")
        self._lista(f, 0, tecla, ["", *disp.TECLAS])
        ttk.Label(f, text=self.t(botao)).grid(row=1, column=0, sticky="w")
        self._botao_aprender(f, nome, 1, 1)

    def _estado_forca(self, pai):
        """O aviso só ocupa lugar quando tem o que dizer; quem o mostra é o _atualizar."""
        acima = pai.pack_slaves()[-1]
        rotulo = tk.Label(pai, anchor="w", justify="left", font=(FONTE, 9), wraplength=LARGURA_TEXTO)
        self._l_forca.append((rotulo, acima))

    # ------------------------------------------------------------ abas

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

    def _aba_ajustes(self, f):
        linha = ttk.Frame(f)
        linha.pack(fill="x")
        ttk.Label(linha, text=self.t("volante_usado")).pack(side="left")
        self.c_volante = ttk.Combobox(linha, state="readonly", width=40, postcommand=self._listar_volantes)
        self.c_volante.pack(side="right")
        self.c_volante.bind("<<ComboboxSelected>>", lambda _e: self._mudar(
            "volante", self._volantes[self.c_volante.current()]))
        self.c_volante.set(self._nome_volante(self.cfg["volante"]))

        self._titulo(f, "direcao")
        self._ajuste(f, "graus_total", 90, 1080, 10, "{:.0f}°")
        self._ajuste(f, "graus_ghub", 40, 1080, 10, "{:.0f}°")
        self._ajuste(f, "zona_morta_jogo", 0, 40, 1, "{:.0f}%")
        self._ajuste(f, "curva", 1.0, 2.5, 0.1, "{:.1f}")
        self._ajuste(f, "suavizacao", 0, 200, 5, "{:.0f} ms", zero=True)
        self._ajuste(f, "folga", 0, 10, 0.5, "{:.1f}°", zero=True)
        self._ajuste(f, "sens_esquerda", 50, 200, 5, "{:.0f}%", dica=False)
        self._ajuste(f, "sens_direita", 50, 200, 5, "{:.0f}%")

        self._titulo(f, "sec_centro")
        self._ajuste(f, "centro_ajuste", -20, 20, 0.5, "{:+.1f}°")
        self._ajuste(f, "centro_neutro", 0, 10, 0.5, "{:.1f}°", zero=True)
        self._ajuste(f, "mola", 0, 100, 5, "{:.0f}%", zero=True)
        self._estado_forca(f)

        self._titulo(f, "sec_curvas")
        linha = ttk.Frame(f)
        linha.pack(fill="x", pady=(0, 8))
        self.c_curva = ttk.Combobox(linha, state="readonly", width=14, values=[self.t(c) for c in CURVAS])
        self.c_curva.current(CURVAS.index(self.curva_vista))
        self.c_curva.pack(side="left", padx=(0, 12))
        self.c_curva.bind("<<ComboboxSelected>>", lambda _e: self._ver_curva(
            CURVAS[self.c_curva.current()]))
        self.v_curva = tk.BooleanVar()
        ttk.Checkbutton(linha, text=self.t("curva_usar"), variable=self.v_curva,
                        command=lambda: self._mudar_curva(ligada=self.v_curva.get())).pack(side="left")
        ttk.Button(linha, text=self.t("curva_reta"), command=self._endireitar_curva).pack(side="right")
        self.editor = EditorCurva(f, lambda pontos: self._mudar_curva(pontos=pontos, salvar=False),
                                  self._salvar)
        self.editor.pack(anchor="w", pady=(0, 6))
        self._dica(f, "curvas_dica")
        self._ver_curva(self.curva_vista)

    def _aba_cambio(self, f):
        self._opcao(f, "cambio_manual")
        self._opcao(f, "cambio_embreagem")
        self._opcao(f, "embreagem_progressiva")
        self._dica(f, "embreagem_progressiva_dica", 4)
        self._opcao(f, "borboletas")
        self._dica(f, "borboletas_dica", 4)
        linha = ttk.Frame(f)
        linha.pack(anchor="w")
        for coluna, (chave, nome) in enumerate((("marcha_sobe", "(subir)"), ("marcha_desce", "(descer)"))):
            ttk.Label(linha, text=self.t(chave)).grid(row=0, column=coluna * 2, sticky="w")
            self._botao_aprender(linha, nome, 0, coluna * 2 + 1)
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
        self.l_embreagem = tk.Label(f, font=(FONTE, 9), anchor="w", justify="left",
                                    wraplength=LARGURA_TEXTO)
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
        ttk.Label(f, foreground=CINZA, wraplength=LARGURA_TEXTO, justify="left",
                  text=self.t("cambio_dica")).pack(anchor="w", pady=10)

        self._ajuste(f, "tempo_neutro", 0.3, 3.0, 0.1, "{:.1f} s")
        self._ajuste(f, "tempo_troca", 0, 1, 0.05, "{:.2f} s", zero=True)
        self._atalho(f, "tecla_cambio", "botao_cambio", "(cambio)")

    def _limite(self, pai, i):
        quadro = ttk.Frame(pai)
        quadro.grid(row=i + 1, column=2, sticky="w")
        valores = limites(self.cfg)
        valor = ttk.Label(quadro, width=5, text=f"{valores[i]}%")

        def mudou(texto):
            v = round(float(texto) / 5) * 5
            valor.config(text=f"{v}%")
            valores[i] = v

        escala = ttk.Scale(quadro, from_=5, to=100, length=210, value=valores[i],
                           command=mudou)
        escala.pack(side="left", padx=(0, 6))
        valor.pack(side="left")
        escala.bind("<ButtonRelease-1>", lambda _e: self._salvar())
        escala.bind("<KeyRelease>", lambda _e: self._salvar())

    def _aba_botoes(self, f):
        self.l_apertado = ttk.Label(f)
        self.l_apertado.pack(anchor="w", pady=(0, 8))
        tabela = ttk.Frame(f)
        tabela.pack(anchor="w")
        for n, nome in enumerate(["(alternar)", *BOTOES_XBOX]):
            linha, coluna = n // 2, n % 2 * 2
            rotulo = self.t("liga_volante") if nome == "(alternar)" else self._nome_botao(nome)
            ttk.Label(tabela, text=rotulo).grid(row=linha, column=coluna, sticky="w", padx=(0, 8))
            self._botao_aprender(tabela, nome, linha, coluna + 1)
        ttk.Label(f, foreground=CINZA, wraplength=LARGURA_TEXTO, justify="left",
                  text=self.t("botoes_dica")).pack(anchor="w", pady=8)
        extra = ttk.Frame(f)
        extra.pack(anchor="w")
        ttk.Label(extra, text=self.t("volante_tecla")).grid(row=0, column=0, sticky="w")
        self._lista(extra, 0, "tecla_alternar", ["", *disp.TECLAS])
        ttk.Label(extra, text=self.t("embreagem_aperta")).grid(row=1, column=0, sticky="w")
        self._lista(extra, 1, "embreagem_vira", ["", *BOTOES_XBOX])

        self._titulo(f, "sec_teclado")
        self._opcao(f, "teclado")
        self._dica(f, "teclado_dica")
        tabela = ttk.Frame(f)
        tabela.pack(anchor="w")
        nomes = ["", *disp.TECLADO]
        for i, (_botao, tecla) in enumerate(self.cfg["teclas"]):
            linha, coluna = i // 2, i % 2 * 2
            self._botao_aprender(tabela, f"tecla {i}", linha, coluna)
            c = ttk.Combobox(tabela, state="readonly", width=9, height=14,
                             values=[self._nome_tecla(n) for n in nomes])
            c.set(self._nome_tecla(tecla))
            c.bind("<<ComboboxSelected>>", lambda _e, i=i, c=c: self._escolher_tecla(i, nomes[c.current()]))
            c.grid(row=linha, column=coluna + 1, padx=(0, 20), pady=2)

    def _aba_overlay(self, f):
        self._opcao(f, "overlay", self._mudar_overlay)
        self._dica(f, "overlay_dica")
        self._titulo(f, "sec_mostrar", 4)
        tabela = ttk.Frame(f)
        tabela.pack(fill="x")
        for n, item in enumerate(ITENS):
            v = self._vars[f"item_{item}"] = tk.BooleanVar(value=item in self.cfg["overlay_itens"])
            ttk.Checkbutton(tabela, text=self.t(f"item_{item}"), variable=v,
                            command=self._mudar_itens).grid(row=n // 2, column=n % 2, sticky="w", padx=(0, 20))
        self._titulo(f, "sec_aparencia")
        tabela = ttk.Frame(f)
        tabela.pack(anchor="w", pady=(0, 8))
        for linha, (chave, opcoes, prefixo) in enumerate((("overlay_tema", TEMAS, "tema_"),
                                                          ("overlay_canto", CANTOS, "canto_"))):
            ttk.Label(tabela, text=self.t(chave)).grid(row=linha, column=0, sticky="w")
            c = ttk.Combobox(tabela, state="readonly", width=22, values=[self.t(prefixo + o) for o in opcoes])
            c.set(self.t(prefixo + self.cfg[chave]))
            c.bind("<<ComboboxSelected>>", lambda _e, chave=chave, opcoes=opcoes, c=c: self._mudar_overlay(
                chave, opcoes[c.current()]))
            c.grid(row=linha, column=1, padx=8, pady=2, sticky="w")
        if self.cfg["overlay_canto"] == "inf_livre":
            for chave in ("overlay_x", "overlay_y"):
                self._ajuste(f, chave, 0, 100, 1, "{:.0f}%", dica=False, ao_mudar=self._previa)
        for chave, minimo, maximo, passo in (("overlay_tamanho", 60, 200, 10), ("overlay_opacidade", 30, 100, 5)):
            self._ajuste(f, chave, minimo, maximo, passo, "{:.0f}%", dica=False, ao_mudar=self._previa)
        linha = ttk.Frame(f)
        linha.pack(anchor="w", pady=(4, 0))
        ttk.Label(linha, text=self.t("freio_de_mao")).grid(row=0, column=0, sticky="w")
        self._lista(linha, 0, "freio_de_mao", list(BOTOES_XBOX))
        self._dica(f, "freio_de_mao_dica")

    def _aba_extras(self, f):
        self._opcao(f, "auto_ligar")
        self._dica(f, "auto_ligar_dica", 14)
        self._opcao(f, "piloto")
        self._dica(f, "piloto_dica", 4)
        self._atalho(f, "tecla_piloto", "botao_piloto", "(piloto)")
        ttk.Frame(f, height=14).pack()
        self._ajuste(f, "vibracao", 0, 100, 5, "{:.0f}%", zero=True)
        self._estado_forca(f)
        ttk.Frame(f, height=14).pack()
        self._opcao(f, "juntar_controle")
        self._dica(f, "juntar_controle_dica", 14)
        self._opcao(f, "avisar_versao", self._mudar_aviso)
        self._dica(f, "avisar_versao_dica")
