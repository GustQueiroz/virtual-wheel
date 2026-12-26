"""Textos da tela em português, inglês, espanhol e francês."""

IDIOMAS = {"pt": "Português", "en": "English", "es": "Español", "fr": "Français"}

# chave: (português, inglês, espanhol, francês)
TEXTOS = {
    # presets
    "preset": ("Preset", "Preset", "Perfil", "Profil"),
    "salvar": ("Salvar", "Save", "Guardar", "Enregistrer"),
    "salvar_como": ("Salvar como...", "Save as...", "Guardar como...", "Enregistrer sous..."),
    "apagar": ("Apagar", "Delete", "Eliminar", "Supprimer"),
    "nao_salvo": ("Ajustes atuais ainda não salvos em um preset",
                  "Current settings not saved to a preset yet",
                  "Ajustes actuales aún sin guardar en un perfil",
                  "Réglages actuels non enregistrés dans un profil"),
    "trocar_titulo": ("Trocar de preset", "Switch preset", "Cambiar de perfil", "Changer de profil"),
    "trocar_pergunta": (
        'Os ajustes atuais não estão salvos e serão perdidos.\nCarregar "{nome}" mesmo assim?',
        'The current settings are not saved and will be lost.\nLoad "{nome}" anyway?',
        'Los ajustes actuales no están guardados y se perderán.\n¿Cargar "{nome}" de todos modos?',
        'Les réglages actuels ne sont pas enregistrés et seront perdus.\nCharger "{nome}" quand même ?'),
    "salvar_titulo": ("Salvar preset", "Save preset", "Guardar perfil", "Enregistrer le profil"),
    "salvar_nome": ("Nome do preset (ex.: GTA V):", "Preset name (e.g. GTA V):",
                    "Nombre del perfil (ej.: GTA V):", "Nom du profil (ex. : GTA V) :"),
    "salvar_existe": ('Já existe "{nome}". Substituir?', '"{nome}" already exists. Replace it?',
                      'Ya existe "{nome}". ¿Reemplazarlo?', '"{nome}" existe déjà. Le remplacer ?'),
    "apagar_titulo": ("Apagar preset", "Delete preset", "Eliminar perfil", "Supprimer le profil"),
    "apagar_pergunta": ('Apagar "{nome}"? Os ajustes atuais continuam valendo.',
                        'Delete "{nome}"? The current settings stay in use.',
                        '¿Eliminar "{nome}"? Los ajustes actuales se mantienen.',
                        'Supprimer "{nome}" ? Les réglages actuels restent actifs.'),

    "importar": ("Importar...", "Import...", "Importar...", "Importer..."),
    "exportar": ("Exportar...", "Export...", "Exportar...", "Exporter..."),
    "importar_erro": ("Não deu para importar: {motivo}.", "Could not import: {motivo}.",
                      "No se pudo importar: {motivo}.", "Importation impossible : {motivo}."),
    "exportar_erro": ("Não deu para salvar o arquivo: {motivo}", "Could not save the file: {motivo}",
                      "No se pudo guardar el archivo: {motivo}",
                      "Impossible d'enregistrer le fichier : {motivo}"),
    "arquivo_grande": ("o arquivo é grande demais para ser um preset", "the file is too big to be a preset",
                       "el archivo es demasiado grande para ser un perfil",
                       "le fichier est trop gros pour être un profil"),
    "arquivo_outro": ("o arquivo não é um preset do Virtual Wheel",
                      "the file is not a Virtual Wheel preset",
                      "el archivo no es un perfil de Virtual Wheel",
                      "le fichier n'est pas un profil Virtual Wheel"),
    "arquivo_invalido": ("o preset tem valores inválidos", "the preset has invalid values",
                         "el perfil tiene valores no válidos", "le profil contient des valeurs invalides"),
    "preset_outro_volante": ("Preset de outro volante: seus botões foram mantidos",
                             "Preset for another wheel: your buttons were kept",
                             "Perfil de otro volante: se mantuvieron tus botones",
                             "Profil d'un autre volant : vos boutons sont conservés"),
    "fabrica_fixo": ("Os presets com ★ vêm com o app e não podem ser apagados.",
                     "Presets marked ★ come with the app and can't be deleted.",
                     "Los perfiles con ★ vienen con la app y no se pueden eliminar.",
                     "Les profils marqués ★ sont fournis avec l'app et ne peuvent pas être supprimés."),
    "ja_aberto": ("O Virtual Wheel já está aberto.", "Virtual Wheel is already open.",
                  "Virtual Wheel ya está abierto.", "Virtual Wheel est déjà ouvert."),

    # abas
    "aba_dirigir": ("Dirigir", "Drive", "Conducir", "Conduire"),
    "aba_ajustes": ("Ajustes", "Settings", "Ajustes", "Réglages"),
    "aba_cambio": ("Câmbio", "Gearbox", "Cambio", "Boîte de vitesses"),
    "aba_botoes": ("Botões", "Buttons", "Botones", "Boutons"),

    # aba Dirigir
    "volante_ok": ("{nome} funcionando", "{nome} working", "{nome} funcionando", "{nome} opérationnel"),
    "volante_mexa": ("Volante encontrado: mexa nele para começar", "Wheel found: move it to start",
                     "Volante encontrado: muévelo para empezar", "Volant détecté : bougez-le pour commencer"),
    "volante_falta": ("Nenhum volante conhecido. Se o seu for outro, escolha-o na aba Ajustes",
                      "No known wheel found. If yours is another model, pick it in the Settings tab",
                      "Ningún volante conocido. Si el tuyo es otro, elígelo en la pestaña Ajustes",
                      "Aucun volant connu. Si le vôtre est différent, choisissez-le dans Réglages"),
    "volante_voltando": ("Volante desconectado. Ligue o cabo e ele volta sozinho",
                         "Wheel disconnected. Plug it back in and it resumes by itself",
                         "Volante desconectado. Conéctalo y volverá solo",
                         "Volant déconnecté. Rebranchez-le, il reviendra tout seul"),
    "volante_novo": ("{nome} reconhecido, com botões e marchas prontos. Calibre os pedais aqui. "
                     "Na lista de presets há um pronto para ele.",
                     "{nome} recognized, with buttons and gears ready. Calibrate the pedals here. "
                     "There is a ready-made preset for it in the list.",
                     "{nome} reconocido, con botones y marchas listos. Calibra los pedales aquí. "
                     "En la lista de perfiles hay uno listo para él.",
                     "{nome} reconnu, boutons et vitesses déjà prêts. Calibrez les pédales ici. "
                     "Un profil tout prêt l'attend dans la liste."),
    "volante_novo_ensinar": (
        "{nome}: calibre os pedais aqui e ensine os botões nas abas Botões e Câmbio. É só uma vez.",
        "{nome}: calibrate the pedals here and teach the buttons in the Buttons and Gearbox tabs. "
        "You only do this once.",
        "{nome}: calibra los pedales aquí y enseña los botones en las pestañas Botones y Cambio. "
        "Solo se hace una vez.",
        "{nome} : calibrez les pédales ici et apprenez les boutons dans les onglets Boutons et Boîte "
        "de vitesses. Une seule fois suffit."),
    "virtual_ok": ("Controle virtual criado", "Virtual controller created",
                   "Mando virtual creado", "Manette virtuelle créée"),
    "virtual_driver": ("Falta instalar o driver ViGEmBus", "The ViGEmBus driver is not installed",
                       "Falta instalar el controlador ViGEmBus", "Le pilote ViGEmBus n'est pas installé"),
    "virtual_parado": ("O ViGEmBus está instalado, mas parado. Reinicie o computador",
                       "ViGEmBus is installed but not running. Restart the computer",
                       "ViGEmBus está instalado, pero detenido. Reinicia el ordenador",
                       "ViGEmBus est installé mais arrêté. Redémarrez l'ordinateur"),
    "driver_pergunta": (
        "O app precisa do ViGEmBus, um driver gratuito que cria o controle virtual.\n\n"
        "Abrir a página oficial para baixar? Depois de instalar, o app continua sozinho.",
        "The app needs ViGEmBus, a free driver that creates the virtual controller.\n\n"
        "Open the official download page? Once it is installed, the app carries on by itself.",
        "La app necesita ViGEmBus, un controlador gratuito que crea el mando virtual.\n\n"
        "¿Abrir la página oficial de descarga? Al instalarlo, la app sigue sola.",
        "L'app a besoin de ViGEmBus, un pilote gratuit qui crée la manette virtuelle.\n\n"
        "Ouvrir la page officielle de téléchargement ? Une fois installé, l'app continue toute seule."),
    "virtual_criando": ("Controle virtual: criando...", "Virtual controller: creating...",
                        "Mando virtual: creando...", "Manette virtuelle : création..."),
    "virtual_erro": ("Controle virtual: {erro}", "Virtual controller: {erro}",
                     "Mando virtual: {erro}", "Manette virtuelle : {erro}"),
    "erro_recusou": ("o ViGEmBus recusou criar o controle", "ViGEmBus refused to create the controller",
                     "ViGEmBus se negó a crear el mando", "ViGEmBus a refusé de créer la manette"),
    "abrir_driver": ("Abrir página do driver", "Open driver page",
                     "Abrir página del controlador", "Ouvrir la page du pilote"),
    "fisico_nenhum": ("Nenhum controle físico (normal com mouse e teclado)",
                      "No physical controller (normal with mouse and keyboard)",
                      "Ningún mando físico (normal con ratón y teclado)",
                      "Aucune manette physique (normal au clavier et à la souris)"),
    "fisico_antes": ("Tire e recoloque o USB do controle físico (ele veio antes do virtual)",
                     "Unplug and replug your controller's USB (it came before the virtual one)",
                     "Desconecta y reconecta el USB del mando físico (llegó antes que el virtual)",
                     "Débranchez et rebranchez l'USB de la manette (elle précède la virtuelle)"),
    "fisico_ok": ("Controle físico conectado", "Physical controller connected",
                  "Mando físico conectado", "Manette physique connectée"),
    "ligado": ("VOLANTE LIGADO", "WHEEL ON", "VOLANTE ACTIVADO", "VOLANT ACTIVÉ"),
    "desligado": ("VOLANTE DESLIGADO", "WHEEL OFF", "VOLANTE DESACTIVADO", "VOLANT DÉSACTIVÉ"),
    "atalho": ("Liga/desliga no jogo: {opcoes}", "Turn on/off in game: {opcoes}",
               "Activar/desactivar en el juego: {opcoes}", "Activer/désactiver en jeu : {opcoes}"),
    "atalho_tecla": ("tecla {tecla}", "{tecla} key", "tecla {tecla}", "touche {tecla}"),
    "atalho_botao": ("botão {n} do volante", "wheel button {n}", "botón {n} del volante",
                     "bouton {n} du volant"),
    "ou": (" ou ", " or ", " o ", " ou "),
    "nenhum": ("nenhum", "none", "ninguno", "aucun"),
    "volante": ("Volante", "Wheel", "Volante", "Volant"),
    "acelerador": ("Acelerador", "Accelerator", "Acelerador", "Accélérateur"),
    "freio": ("Freio", "Brake", "Freno", "Frein"),
    "embreagem": ("Embreagem", "Clutch", "Embrague", "Embrayage"),
    "marcar_centro": ("Marcar centro", "Set center", "Fijar centro", "Définir le centre"),
    "calibrar": ("Calibrar", "Calibrate", "Calibrar", "Calibrer"),
    "recalibrar": ("Recalibrar", "Recalibrate", "Recalibrar", "Recalibrer"),
    "mexa_primeiro": ("Mexa no volante primeiro.", "Move the wheel first.",
                      "Mueve el volante primero.", "Bougez d'abord le volant."),
    "muito_virado": ("O volante está muito virado. Deixe-o reto e tente de novo.",
                     "The wheel is turned too far. Straighten it and try again.",
                     "El volante está muy girado. Ponlo recto e inténtalo de nuevo.",
                     "Le volant est trop tourné. Remettez-le droit et réessayez."),
    "centro_ok": ("Centro marcado.", "Center set.", "Centro fijado.", "Centre défini."),
    "calibrar_instrucao": (
        "{pedal}: aperte ATÉ O FUNDO e SOLTE. Não mexa nos outros pedais. ({s})",
        "{pedal}: press ALL THE WAY DOWN and RELEASE. Don't touch the other pedals. ({s})",
        "{pedal}: pisa HASTA EL FONDO y SUELTA. No toques los otros pedales. ({s})",
        "{pedal} : appuyez À FOND puis RELÂCHEZ. Ne touchez pas aux autres pédales. ({s})"),
    "calibrar_falhou": (
        "{pedal}: não percebi o pedal. Tente de novo, apertando até o fundo e soltando antes do zero.",
        "{pedal}: pedal not detected. Try again, pressing all the way and releasing before zero.",
        "{pedal}: no detecté el pedal. Inténtalo de nuevo, pisando a fondo y soltando antes del cero.",
        "{pedal} : pédale non détectée. Réessayez en appuyant à fond et en relâchant avant zéro."),
    "calibrar_repetido": ("{pedal} ficou igual a {outro}. Calibre de novo o que estiver errado.",
                          "{pedal} matches {outro}. Recalibrate whichever one is wrong.",
                          "{pedal} quedó igual que {outro}. Vuelve a calibrar el que esté mal.",
                          "{pedal} est identique à {outro}. Recalibrez celui qui est incorrect."),
    "calibrar_ok": ("{pedal}: calibrado.", "{pedal}: calibrated.", "{pedal}: calibrado.",
                    "{pedal} : calibré."),

    # aba Ajustes
    "graus_total": ("Giro total para virar tudo", "Total rotation for full lock",
                    "Giro total para girar al máximo", "Rotation totale pour braquer à fond"),
    "graus_total_dica": ("Menor = direção mais rápida. Para GTA, comece em 360°.",
                         "Lower = faster steering. For GTA, start at 360°.",
                         "Menor = dirección más rápida. Para GTA, empieza en 360°.",
                         "Plus bas = direction plus vive. Pour GTA, commencez à 360°."),
    "volante_usado": ("Volante usado", "Wheel in use", "Volante en uso", "Volant utilisé"),
    "volante_auto": ("Reconhecer sozinho", "Detect automatically", "Detectar automáticamente",
                     "Détection automatique"),
    "graus_ghub": ("Ângulo configurado no programa do volante", "Angle set in the wheel's software",
                   "Ángulo configurado en el programa del volante",
                   "Angle configuré dans le logiciel du volant"),
    "graus_ghub_dica": ("Precisa ser igual ao do programa do fabricante (no G HUB, 'Operating range').",
                        "Must match the maker's software (in G HUB, 'Operating range').",
                        "Debe coincidir con el programa del fabricante (en G HUB, 'Operating range').",
                        "Doit correspondre au logiciel du fabricant (dans G HUB, « Operating range »)."),
    "zona_morta_jogo": ("Compensar zona morta do jogo", "Compensate for the game's dead zone",
                        "Compensar la zona muerta del juego", "Compenser la zone morte du jeu"),
    "zona_morta_jogo_dica": (
        "Suba se o carro demora a responder no centro; desça se ele fica nervoso.",
        "Raise it if the car is slow to respond near center; lower it if it feels twitchy.",
        "Súbelo si el coche tarda en responder en el centro; bájalo si se pone nervioso.",
        "Augmentez si la voiture réagit tard au centre ; baissez si elle est nerveuse."),
    "curva": ("Suavidade no centro", "Center smoothness", "Suavidad en el centro", "Douceur au centre"),
    "curva_dica": ("1.0 = direto. Maior = mais preciso em curvas leves.",
                   "1.0 = direct. Higher = more precise in gentle turns.",
                   "1.0 = directo. Mayor = más preciso en curvas suaves.",
                   "1.0 = direct. Plus haut = plus précis dans les courbes légères."),
    "juntar": ("Juntar meu controle físico com o volante", "Combine my physical controller with the wheel",
               "Unir mi mando físico con el volante", "Combiner ma manette physique avec le volant"),
    "juntar_dica": ("Os dois viram um só controle para o jogo.", "The game sees both as a single controller.",
                    "El juego ve los dos como un solo mando.",
                    "Le jeu voit les deux comme une seule manette."),

    # aba Câmbio
    "cambio_manual": ("Câmbio manual", "Manual gearbox", "Cambio manual", "Boîte manuelle"),
    "cambio_embreagem": ("Só trocar de marcha com a embreagem pisada",
                         "Only shift gears with the clutch pressed",
                         "Cambiar de marcha solo con el embrague pisado",
                         "Changer de vitesse uniquement avec l'embrayage enfoncé"),
    "num_marchas": ("Quantidade de marchas (contando a ré)", "Number of gears (including reverse)",
                    "Número de marchas (incluida la marcha atrás)",
                    "Nombre de vitesses (marche arrière comprise)"),
    "col_marcha": ("Marcha", "Gear", "Marcha", "Vitesse"),
    "col_posicao": ("Posição no câmbio", "Shifter position", "Posición de la palanca", "Position du levier"),
    "col_limite": ("Limite do acelerador", "Accelerator limit", "Límite del acelerador",
                   "Limite d'accélérateur"),
    "re": ("{ordinal} (ré)", "{ordinal} (reverse)", "{ordinal} (marcha atrás)", "{ordinal} (marche arr.)"),
    "cambio_dica": (
        "Para ensinar uma marcha, clique no botão dela e engate a marcha.\n"
        "O pedal até o fundo dá o limite da marcha. No ponto morto não acelera, e dele só entram "
        "a 1ª e a ré.\n"
        "Na ré os pedais se invertem: o acelerador anda para trás e o freio segura.",
        "To teach a gear, click its button and engage the gear.\n"
        "Pressing the pedal all the way gives the gear's limit. Neutral doesn't accelerate, and only "
        "1st and reverse can be engaged from it.\n"
        "In reverse the pedals swap: the accelerator moves backwards and the brake holds.",
        "Para enseñar una marcha, haz clic en su botón y engrana la marcha.\n"
        "El pedal a fondo da el límite de la marcha. En punto muerto no acelera, y desde ahí solo "
        "entran la 1.ª y la marcha atrás.\n"
        "En marcha atrás los pedales se invierten: el acelerador va hacia atrás y el freno frena.",
        "Pour apprendre une vitesse, cliquez sur son bouton et engagez-la.\n"
        "La pédale à fond donne la limite de la vitesse. Au point mort, pas d'accélération, et seules "
        "la 1re et la marche arrière peuvent être engagées.\n"
        "En marche arrière les pédales s'inversent : l'accélérateur recule et le frein retient."),
    "tempo_neutro": ("Tempo parado no neutro até virar ponto morto",
                     "Time resting in neutral before it counts",
                     "Tiempo parado en neutro para contar como punto muerto",
                     "Temps au neutre avant de compter comme point mort"),
    "tempo_neutro_dica": ("Suba se uma troca lenta for recusada.", "Raise it if a slow shift is refused.",
                          "Súbelo si se rechaza un cambio lento.",
                          "Augmentez si un changement lent est refusé."),
    "cambio_tecla": ("Ligar/desligar câmbio: tecla", "Gearbox on/off: key",
                     "Activar/desactivar cambio: tecla", "Activer/désactiver la boîte : touche"),
    "cambio_botao": ("Ligar/desligar câmbio: volante", "Gearbox on/off: wheel",
                     "Activar/desactivar cambio: volante", "Activer/désactiver la boîte : volant"),
    "overlay": ("Mostrar a marcha por cima do jogo", "Show the gear on top of the game",
                "Mostrar la marcha sobre el juego", "Afficher la vitesse par-dessus le jeu"),
    "overlay_dica": ("O jogo precisa estar em janela sem bordas, e não em tela cheia exclusiva.",
                     "The game must run in borderless window mode, not exclusive fullscreen.",
                     "El juego debe estar en ventana sin bordes, no en pantalla completa exclusiva.",
                     "Le jeu doit être en fenêtré sans bordure, pas en plein écran exclusif."),
    "canto_sup_esq": ("Em cima, à esquerda", "Top left", "Arriba a la izquierda", "En haut à gauche"),
    "canto_sup_dir": ("Em cima, à direita", "Top right", "Arriba a la derecha", "En haut à droite"),
    "canto_inf_esq": ("Embaixo, à esquerda", "Bottom left", "Abajo a la izquierda", "En bas à gauche"),
    "canto_inf_dir": ("Embaixo, à direita", "Bottom right", "Abajo a la derecha", "En bas à droite"),
    "posicoes_faltando": ("Falta ensinar marchas: clique em cada posição com “-” e engate a marcha",
                          "Some gears are not taught yet: click each “-” position and engage the gear",
                          "Faltan marchas por enseñar: haz clic en cada posición con “-” y engrana",
                          "Vitesses à apprendre : cliquez sur chaque position « - » et engagez-la"),
    "cambio_desligado": ("Câmbio manual desligado", "Manual gearbox off", "Cambio manual desactivado",
                         "Boîte manuelle désactivée"),
    "cambio_automatico": ("Câmbio automático", "Automatic gearbox", "Cambio automático",
                          "Boîte automatique"),
    "cambio_estado": ("Câmbio manual: {estado}", "Manual gearbox: {estado}", "Cambio manual: {estado}",
                      "Boîte manuelle : {estado}"),
    "nao_entrou": ("{marcha} não entrou", "{marcha} refused", "{marcha} no entró", "{marcha} refusée"),
    "marcha_limite": ("{marcha}, até {limite}%", "{marcha}, up to {limite}%", "{marcha}, hasta {limite}%",
                      "{marcha}, jusqu'à {limite}%"),
    "ponto_morto": ("Ponto morto", "Neutral", "Punto muerto", "Point mort"),
    "recusada_aviso": ("Pedais desligados: do ponto morto, engate a 1ª ou a ré",
                       "Pedals disabled: from neutral, engage 1st or reverse",
                       "Pedales desactivados: desde punto muerto, engrana la 1.ª o la marcha atrás",
                       "Pédales désactivées : depuis le point mort, engagez la 1re ou la marche arrière"),
    "embreagem_calibre": ("Calibre a embreagem na aba Dirigir para usar esta opção.",
                          "Calibrate the clutch in the Drive tab to use this option.",
                          "Calibra el embrague en la pestaña Conducir para usar esta opción.",
                          "Calibrez l'embrayage dans l'onglet Conduire pour utiliser cette option."),
    "embreagem_pode": ("Embreagem pisada: pode trocar", "Clutch pressed: you can shift",
                       "Embrague pisado: puedes cambiar", "Embrayage enfoncé : vous pouvez changer"),
    "embreagem_pise": ("Alavanca na {marcha}: pise na embreagem para a troca valer",
                       "Lever in {marcha}: press the clutch to complete the shift",
                       "Palanca en {marcha}: pisa el embrague para completar el cambio",
                       "Levier en {marcha} : appuyez sur l'embrayage pour valider"),
    "embreagem_pise_neutro": ("Alavanca no ponto morto: pise na embreagem para a troca valer",
                              "Lever in neutral: press the clutch to complete the shift",
                              "Palanca en punto muerto: pisa el embrague para completar el cambio",
                              "Levier au point mort : appuyez sur l'embrayage pour valider"),

    # aba Botões
    "apertado": ("Apertado agora: {botoes}", "Pressed now: {botoes}", "Pulsado ahora: {botoes}",
                 "Enfoncé : {botoes}"),
    "botao": ("Botão {n}", "Button {n}", "Botón {n}", "Bouton {n}"),
    "liga_volante": ("Liga/desliga volante", "Wheel on/off", "Volante sí/no", "Volant oui/non"),
    "dir_Cima": ("Cima", "Up", "Arriba", "Haut"),
    "dir_Baixo": ("Baixo", "Down", "Abajo", "Bas"),
    "dir_Esquerda": ("Esquerda", "Left", "Izquierda", "Gauche"),
    "dir_Direita": ("Direita", "Right", "Derecha", "Droite"),
    "botoes_dica": (
        "Clique e aperte o botão no volante. Clique direito limpa. O direcional do volante já "
        "funciona sozinho.",
        "Click, then press the button on the wheel. Right-click clears it. The wheel's D-pad already "
        "works by itself.",
        "Haz clic y pulsa el botón en el volante. Clic derecho lo borra. La cruceta del volante ya "
        "funciona sola.",
        "Cliquez, puis appuyez sur le bouton du volant. Clic droit pour effacer. La croix du volant "
        "fonctionne déjà toute seule."),
    "volante_tecla": ("Tecla que liga/desliga", "On/off key", "Tecla para activar/desactivar",
                      "Touche activer/désactiver"),
    "embreagem_aperta": ("Embreagem aperta", "Clutch presses", "El embrague pulsa",
                         "L'embrayage appuie sur"),
    "aperte_agora": ("Aperte agora...", "Press now...", "Pulsa ahora...", "Appuyez..."),
    "engate_agora": ("Engate agora...", "Shift now...", "Engrana ahora...", "Engagez..."),
}

_ORDEM = list(IDIOMAS)


def traduzir(idioma, chave, **valores):
    """Texto no idioma pedido. O que não é chave (erros do Windows, por exemplo) volta igual."""
    if chave not in TEXTOS:
        return chave
    texto = TEXTOS[chave][_ORDEM.index(idioma)]
    return texto.format(**valores) if valores else texto


def ordinal(idioma, n):
    if idioma == "en":
        return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n, 'th')}"
    if idioma == "fr":
        return "1re" if n == 1 else f"{n}e"
    return f"{n}.ª" if idioma == "es" else f"{n}ª"
