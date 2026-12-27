"""Virtual Wheel: usa um volante de PC como um controle de Xbox em qualquer jogo."""
import copy
import os
import re
import sys
import time
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

import atualizacao
import dispositivos as disp
import overlay
import tema
import volantes
from abas import PEDAIS, URL_DRIVER, Abas
from compartilhar import exportar, importar, limpar_nome
from forca import FORCAS, Forca
from idiomas import IDIOMAS, traduzir
from logitech import Giro
from mapeamento import (BOTOES_XBOX, CONFIG_PADRAO, MODELOS_CURVA, RETA, calibrar_pedal, embreagem_pisada,
                        giro, limite, posicao_alavanca, pressao, resposta, usa_borboletas)
from motor import ATALHOS, Motor
from presets import CHAVES, Presets, gravar_json, ler_json, liberar_botao, migrar
from tema import AZUL, CINZA, TEXTO, VERDE, VERMELHO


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


def carregar_config():
    cfg = copy.deepcopy(CONFIG_PADRAO)
    salvo = migrar(ler_json(ARQUIVO))
    if salvo:  # até a versão 1.0 só existia o G920
        salvo.setdefault("aparelho", volantes.G920)
        salvo.setdefault("borboletas_botoes", volantes.borboletas(salvo["aparelho"]))
    cfg.update({k: v for k, v in salvo.items() if k in cfg})
    if cfg["idioma"] not in IDIOMAS:
        cfg["idioma"] = disp.idioma_do_windows()
    return cfg


def salvar_config(cfg):
    gravar_json(ARQUIVO, cfg)


class App(Abas, tk.Tk):
    BORBOLETAS = ("(subir)", "(descer)")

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
        self.overlay = overlay.Overlay(self)
        self.pedal_visto = PEDAIS[0]
        self.versao_nova = ""
        self._nome_em_cache = "", ""
        self._mostrar_ate = 0.0  # o overlay aparece um pouco ao ser ligado, para ver onde fica
        self._montar_tela()
        self.update_idletasks()
        disp.barra_escura(self.winfo_id())
        self.forca = Forca(self.motor, disp.janela_principal(self.winfo_id()))
        self.giro = Giro(self.motor)
        self.deiconify()
        self._cambio_salvo = self.cfg["cambio_manual"]
        self.protocol("WM_DELETE_WINDOW", self.fechar)
        self.bind_all("<MouseWheel>", self._rolar)
        for controle in ("TCombobox", "TScale"):  # rolar a aba não pode mudar um ajuste no caminho
            self.unbind_class(controle, "<MouseWheel>")
        self.motor.iniciar()
        self.forca.iniciar()
        self.giro.iniciar()
        if self.cfg["avisar_versao"] and not motor:
            atualizacao.procurar(self._saiu_versao)
        self._atualizar()
        self._procurar_controles()
        self.after(1500, self._checar_driver)

    def t(self, chave, **valores):
        return traduzir(self.cfg["idioma"], chave, **valores)

    def _nome_volante(self, aparelho):
        if not aparelho:
            return self.t("volante_auto")
        return volantes.nome(aparelho) or disp.nome_no_windows(aparelho)

    def _listar_volantes(self):
        ligados = self.motor.volante.listar()
        escolhido = self.cfg["volante"]
        self._volantes = ["", *ligados, *([escolhido] if escolhido and escolhido not in ligados else [])]
        self.c_volante.config(values=[self._nome_volante(v) for v in self._volantes])

    # ------------------------------------------------------------ ações

    def _salvar(self):
        salvar_config(self.cfg)

    def _gravar(self, chave, valor):
        self.cfg[chave] = valor
        self._salvar()

    def _previa(self):
        """Mostra o overlay por alguns segundos, para ver como ficou."""
        self._mostrar_ate = time.monotonic() + 3

    def _mudar_overlay(self, chave, valor):
        self._previa()
        # As réguas da posição só existem na posição livre
        refazer = chave == "overlay_canto" and "inf_livre" in (valor, self.cfg[chave])
        (self._mudar if refazer else self._gravar)(chave, valor)

    def _mudar_itens(self):
        self._previa()
        self._gravar("overlay_itens", [i for i in overlay.ITENS if self._vars[f"item_{i}"].get()])

    def _mudar_aviso(self, chave, valor):
        self._gravar(chave, valor)
        if valor:
            atualizacao.procurar(self._saiu_versao)

    def _saiu_versao(self, versao):
        self.versao_nova = versao  # vem de outra thread; quem mexe na tela é o _atualizar

    def _escolher(self, chave, valor):
        if chave in ATALHOS and valor:  # a mesma tecla não pode fazer duas coisas
            for outra in ATALHOS:
                if self.cfg[outra] == valor:
                    self.cfg[outra] = ""
        self._mudar(chave, valor)

    def _escolher_tecla(self, i, tecla):
        self.cfg["teclas"][i][1] = tecla
        self._salvar()

    def _mudar_curva(self, nome, salvar=True, **valores):
        """O dicionário é trocado inteiro porque o motor o lê ao mesmo tempo, em outra thread."""
        curvas = self.cfg["curvas"]
        self.cfg["curvas"] = {**curvas, nome: {**curvas[nome], **valores}}
        if salvar:
            self._salvar()
        if nome == "direcao":
            self._ver_curva()
        else:
            self._ver_pedal()

    def _ver_curva(self):
        curva = self.cfg["curvas"]["direcao"]
        self.v_curva.set(curva["ligada"])
        self.editor.mostrar(curva["pontos"], curva["ligada"])

    # ------------------------------------------------------------ pedais

    def _escolher_pedal(self, nome):
        self.pedal_visto = nome
        for n, b in self.b_pedais.items():
            b.config(style="Azul.TButton" if n == nome else "TButton")
        for w in self.q_pedal.winfo_children():
            w.destroy()
        self._montar_pedal(self.q_pedal, nome)

    def _mudar_resposta(self, campo, valor):
        todas, nome = self.cfg["resposta"], self.pedal_visto
        self.cfg["resposta"] = {**todas, nome: {**todas[nome], campo: valor}}
        self._ver_pedal()

    def _escolher_modelo(self, modelo):
        self._mudar_curva(self.pedal_visto, ligada=modelo != "normal", pontos=list(MODELOS_CURVA[modelo]))

    def _pedal_normal(self):
        nome = self.pedal_visto
        self.cfg["resposta"] = {**self.cfg["resposta"], nome: dict(CONFIG_PADRAO["resposta"][nome])}
        self._escolher_modelo("normal")
        self.after_idle(self._escolher_pedal, nome)  # o botão clicado também é refeito

    def _ver_pedal(self):
        """Mostra no gráfico e em palavras o que o jogo recebe do pedal escolhido."""
        nome, cfg = self.pedal_visto, self.cfg
        curva = cfg["curvas"][nome]
        pontos = curva["pontos"] if curva["ligada"] else list(RETA)
        modelo = next((m for m, p in MODELOS_CURVA.items() if list(p) == pontos), "minha")
        self.c_modelo.set(self.t(f"modelo_{modelo}"))
        self.editor_pedal.mostrar(pontos, True, lambda t: resposta(t, nome, cfg))
        valores = [round(100 * resposta(n / 100, nome, cfg)) for n in range(101)]
        self._resumo = self.t("pedal_resumo", a=valores[20], b=valores[50], topo=valores[100],
                              cheio=valores.index(valores[100]))

    def _rolar(self, evento):
        # Na lista aberta de um combobox, evento.widget é só um nome e ela já rola sozinha
        aba = self._rolagens.get(self.abas.index("current"))
        if aba and not isinstance(evento.widget, str) and str(evento.widget).startswith(str(aba)):
            aba.rolar(-1 if evento.delta > 0 else 1)

    def _mudar(self, chave, valor):
        """Grava um ajuste que muda outras partes da tela."""
        self._gravar(chave, valor)
        self.after_idle(self._recarregar)  # não dá para destruir a lista dentro do evento dela

    def _recarregar(self):
        """Refaz a tela inteira com os ajustes atuais, na mesma aba e na mesma altura."""
        self.aprendendo, self.motor.pausado = None, False
        aba = self.abas.index("current")
        altura = self._rolagens[aba].posicao if aba in self._rolagens else 0
        for w in self.winfo_children():
            if w is not self.overlay:
                w.destroy()
        self._montar_tela()
        self.abas.select(aba)
        self._abrir_aba()
        if altura:
            self._rolagens[aba].ir_para(altura)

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
        if nome in ("(cambio)", "(piloto)"):
            return self.cfg, "botao_" + nome.strip("()")
        if nome in self.BORBOLETAS:
            return self.cfg["borboletas_botoes"], self.BORBOLETAS.index(nome)
        if nome.startswith("tecla "):
            return self.cfg["teclas"][int(nome.split()[1])], 0
        if nome.startswith("posicao "):
            return self.cfg["posicoes"], int(nome.split()[1])
        return self.cfg["botoes"], nome

    def _definir_botao(self, nome, indice):
        if nome in self.BORBOLETAS:  # continuam sendo RB e LB quando a opção está desligada
            self.cfg["borboletas_botoes"] = [None if i == indice else i for i in self.cfg["borboletas_botoes"]]
        elif indice is not None:  # o botão sai da função que tinha antes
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
                     style="Azul.TButton" if nome == self.aprendendo else "TButton")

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

        piloto = m.piloto
        self._por(self.b_modo, text=self.t("ligado" if m.ligado else "desligado")
                  + ("" if piloto is None else " · " + self.t("piloto_em", n=round(piloto * 100))),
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
        self._mostrar_forca()
        self._por(self.l_versao, text=self.t("versao_nova", v=self.versao_nova) if self.versao_nova else "")
        self._desenhar(m.leitura)
        self._tratar_botoes()
        self.after(33, self._atualizar)

    def _nome_atual(self):
        aparelho = self.cfg["aparelho"]
        if self._nome_em_cache[0] != aparelho:  # o nome pode vir do registro do Windows
            self._nome_em_cache = aparelho, self._nome_volante(aparelho)
        return self._nome_em_cache[1]

    def _mostrar_forca(self):
        cfg, estado, recusados = self.cfg, self.forca.estado, self.forca.recusados
        if estado == "forca_ok" and recusados:
            texto, cor = self.t("forca_parte", nomes=", ".join(map(self.t, recusados))), VERMELHO
        elif estado:
            texto, cor = self.t(estado), VERDE if estado == "forca_ok" else VERMELHO
        else:
            alguma = cfg["forca_geral"] and any(cfg[nome] for nome in (*FORCAS, "mola_volta"))
            texto, cor = self.t("forca_parada" if alguma else "forca_nenhuma"), CINZA
        self._por(self.l_forca, text=texto, fg=cor)
        estado = self.giro.estado
        self._por(self.l_giro, text=self.t(estado, n=self.motor.giro_real) if estado else "",
                  fg=VERDE if estado == "giro_ok" else VERMELHO)

    def _mostrar_overlay(self):
        cfg, m = self.cfg, self.motor
        itens = [i for i in overlay.ITENS if i in cfg["overlay_itens"]] if cfg["overlay"] else []
        caiu = m.ligado and m.volante.caiu and not m.leitura
        if time.monotonic() >= self._mostrar_ate and not caiu:
            if not m.ligado:  # fora do carro, só a luz que diz que o volante está desligado
                itens = [i for i in itens if i == "ativo"]
            elif not cfg["cambio_manual"]:
                itens = [i for i in itens if i not in ("marcha", "recusada")]
        if not itens:
            return self.overlay.esconder()
        self.overlay.mostrar(overlay.Aparencia(
            ("marcha",) if caiu else tuple(itens), *(cfg[f"overlay_{k}"] for k in overlay.Aparencia._fields[1:])),
            overlay.Dados("!", overlay.AMARELO) if caiu else self._dados_overlay())

    def _dados_overlay(self):
        cfg, m, leitura = self.cfg, self.motor, self.motor.leitura
        if not leitura:
            return overlay.Dados(ativo=m.ligado)
        recusada = m.cambio.recusada
        pedais = {p: pressao(leitura, p, cfg) for p in PEDAIS}
        pedais["acelerador"] = max(pedais["acelerador"], m.piloto or 0)
        return overlay.Dados(
            marcha=recusada or m.cambio.marcha or "N", cor=overlay.VERMELHO if recusada else overlay.BRANCO,
            graus=giro(leitura.eixos["x"], cfg), direcao=m.saida.lx / 32767, **pedais,
            freio_mao=bool(m.saida.botoes & BOTOES_XBOX[cfg["freio_de_mao"]]),
            recusada=bool(recusada) or time.monotonic() - m.cambio.recusou_em < 0.7,
            ativo=m.ligado, latencia=m.latencia)

    def _estado(self, rotulo, chave, cor, **valores):
        self._por(rotulo, text="● " + self.t(chave, **valores), fg=cor)

    def _por(self, controle, **opcoes):
        """Só mexe no que mudou, porque a tela é conferida 30 vezes por segundo."""
        if controle is None:
            return  # a aba dele ainda não foi aberta
        if self._na_tela.get(controle) != opcoes:
            self._na_tela[controle] = opcoes
            controle.config(**opcoes)

    def _mostrar_cambio(self, leitura):
        manual = self.cfg["cambio_manual"]
        if manual != self._cambio_salvo:  # mudou na tela, por tecla ou por preset
            self._cambio_salvo = manual
            if "cambio_manual" in self._vars:
                self._vars["cambio_manual"].set(manual)
            self._salvar()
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
        cfg = self.cfg
        if not cfg["cambio_manual"]:
            return "", CINZA
        if None in (cfg["borboletas_botoes"] if cfg["borboletas"] else cfg["posicoes"][:cfg["num_marchas"]]):
            return self.t("borboletas_faltando" if cfg["borboletas"] else "posicoes_faltando"), VERMELHO
        if (cfg["cambio_embreagem"] or cfg["embreagem_progressiva"]) and not cfg["pedais"]["embreagem"]:
            return self.t("embreagem_calibre"), VERMELHO
        if not cfg["cambio_embreagem"] or not leitura:
            return "", CINZA
        if embreagem_pisada(leitura, cfg):
            return self.t("embreagem_pode"), VERDE
        if usa_borboletas(cfg):
            return self.t("embreagem_pise_antes"), CINZA
        alavanca = posicao_alavanca(leitura, self.cfg)
        if alavanca == marcha:
            return "", CINZA
        if alavanca is None:
            return self.t("embreagem_pise_neutro"), VERMELHO
        return self.t("embreagem_pise", marcha=self._nome_marcha(alavanca)), VERMELHO

    def _desenhar(self, leitura):
        if self.painel.winfo_viewable():  # em outra aba ou minimizado, não gasta processador à toa
            self.painel.mostrar(giro(leitura.eixos["x"], self.cfg) if leitura else 0,
                                {p: pressao(leitura, p, self.cfg) if leitura else 0 for p in PEDAIS},
                                self.motor.ligado)
        if self.editor and self.editor.winfo_viewable():
            virado = abs(giro(leitura.eixos["x"], self.cfg)) if leitura else 0
            self.editor.marcar(min(1, virado / (self.cfg["graus_total"] / 2)))
        if self.editor_pedal and self.editor_pedal.winfo_viewable():
            nome = self.pedal_visto
            self.editor_pedal.marcar(pressao(leitura, nome, self.cfg) if leitura else 0)
            calibrado = self.cfg["pedais"][nome]
            self._por(self.l_pedal, text=self._resumo if calibrado else self.t("pedal_sem"),
                      fg=TEXTO if calibrado else VERMELHO)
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
        self.forca.encerrar()  # antes do motor e da janela, que ela usa
        self.giro.encerrar()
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
