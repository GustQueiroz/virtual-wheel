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
    "aba_pedais": ("Pedais", "Pedals", "Pedales", "Pédales"),
    "aba_forca": ("Força", "Force", "Fuerza", "Force"),
    "aba_cambio": ("Câmbio", "Gearbox", "Cambio", "Boîte"),
    "aba_botoes": ("Botões", "Buttons", "Botones", "Boutons"),
    "aba_overlay": ("Overlay", "Overlay", "Overlay", "Overlay"),
    "aba_extras": ("Extras", "Extras", "Extras", "Extras"),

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
        "{nome} : calibrez les pédales ici et apprenez les boutons dans les onglets Boutons et "
        "Boîte. Une seule fois suffit."),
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
    "giro_pelo_app": ("O app ajusta o giro do próprio volante", "Let the app set the wheel's own rotation",
                      "La app ajusta el giro del propio volante", "L'app règle la rotation du volant"),
    "giro_pelo_app_dica": (
        "O volante passa a travar no fim do giro escolhido acima, sem abrir o G HUB. O ajuste de baixo "
        "vira só o ângulo para onde ele volta quando o app fecha.",
        "The wheel itself stops at the rotation chosen above, without opening G HUB. The setting below "
        "becomes just the angle it goes back to when the app closes.",
        "El volante se detiene al final del giro elegido arriba, sin abrir G HUB. El ajuste de abajo pasa "
        "a ser solo el ángulo al que vuelve cuando se cierra la app.",
        "Le volant se bloque à la rotation choisie ci-dessus, sans ouvrir G HUB. Le réglage ci-dessous "
        "devient juste l'angle auquel il revient à la fermeture de l'app."),
    "giro_ok": ("em {n}°", "at {n}°", "en {n}°", "à {n}°"),
    "giro_sem": ("sem resposta", "no response", "sin respuesta", "pas de réponse"),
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
    "juntar_controle": ("Juntar meu controle físico com o volante", "Combine my physical controller with the wheel",
               "Unir mi mando físico con el volante", "Combiner ma manette physique avec le volant"),
    "juntar_controle_dica": ("Os dois viram um só controle para o jogo.", "The game sees both as a single controller.",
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
    "tecla_cambio": ("Ligar/desligar câmbio: tecla", "Gearbox on/off: key",
                     "Activar/desactivar cambio: tecla", "Activer/désactiver la boîte : touche"),
    "botao_cambio": ("Ligar/desligar câmbio: volante", "Gearbox on/off: wheel",
                     "Activar/desactivar cambio: volante", "Activer/désactiver la boîte : volant"),
    "overlay": ("Mostrar informações por cima do jogo", "Show information on top of the game",
                "Mostrar información sobre el juego", "Afficher des informations par-dessus le jeu"),
    "overlay_dica": ("O jogo precisa estar em janela sem bordas, e não em tela cheia exclusiva.",
                     "The game must run in borderless window mode, not exclusive fullscreen.",
                     "El juego debe estar en ventana sin bordes, no en pantalla completa exclusiva.",
                     "Le jeu doit être en fenêtré sans bordure, pas en plein écran exclusif."),
    "canto_sup_esq": ("Em cima, à esquerda", "Top left", "Arriba a la izquierda", "En haut à gauche"),
    "canto_sup_dir": ("Em cima, à direita", "Top right", "Arriba a la derecha", "En haut à droite"),
    "canto_inf_esq": ("Embaixo, à esquerda", "Bottom left", "Abajo a la izquierda", "En bas à gauche"),
    "canto_inf_dir": ("Embaixo, à direita", "Bottom right", "Abajo a la derecha", "En bas à droite"),
    "canto_sup_meio": ("Em cima, no meio", "Top center", "Arriba en el centro", "En haut au centre"),
    "canto_inf_meio": ("Embaixo, no meio", "Bottom center", "Abajo en el centro", "En bas au centre"),
    "canto_inf_livre": ("Eu escolho", "Custom", "Personalizada", "Personnalisée"),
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

    "embreagem_pise_antes": ("Pise na embreagem para trocar de marcha", "Press the clutch to shift",
                             "Pisa el embrague para cambiar de marcha",
                             "Appuyez sur l'embrayage pour changer de vitesse"),
    "embreagem_progressiva": ("Embreagem progressiva", "Progressive clutch", "Embrague progresivo",
                              "Embrayage progressif"),
    "embreagem_progressiva_dica": (
        "A força do motor diminui conforme você pisa, em vez de cortar de uma vez.",
        "Engine power fades as you press the pedal, instead of being cut all at once.",
        "La fuerza del motor baja a medida que pisas, en lugar de cortarse de golpe.",
        "La puissance baisse à mesure que vous appuyez, au lieu d'être coupée d'un coup."),
    "borboletas": ("Trocar de marcha pelas borboletas (sequencial)", "Shift with the paddles (sequential)",
                   "Cambiar con las levas (secuencial)", "Changer avec les palettes (séquentiel)"),
    "borboletas_dica": (
        "Substitui a alavanca. A ordem é ré, ponto morto, 1ª, 2ª... Enquanto estiver ligado, estes dois "
        "botões não fazem mais nada no jogo.",
        "Replaces the shifter. The order is reverse, neutral, 1st, 2nd... While it is on, these two "
        "buttons do nothing else in the game.",
        "Sustituye a la palanca. El orden es marcha atrás, punto muerto, 1.ª, 2.ª... Mientras esté "
        "activado, estos dos botones no hacen nada más en el juego.",
        "Remplace le levier. L'ordre est marche arrière, point mort, 1re, 2e... Tant que c'est activé, "
        "ces deux boutons ne font rien d'autre dans le jeu."),
    "borboletas_faltando": ("Ensine as duas borboletas: clique em cada botão com “-” e aperte a borboleta",
                            "Teach both paddles: click each “-” button and pull the paddle",
                            "Enseña las dos levas: haz clic en cada botón con “-” y pulsa la leva",
                            "Apprenez les deux palettes : cliquez sur chaque « - » et actionnez-la"),
    "marcha_sobe": ("Sobe", "Up", "Sube", "Monte"),
    "marcha_desce": ("Desce", "Down", "Baja", "Descend"),
    "tempo_troca": ("Tempo de cada troca de marcha", "Time taken by each shift",
                    "Tiempo de cada cambio de marcha", "Durée de chaque changement de vitesse"),
    "tempo_troca_dica": ("O carro não acelera durante esse tempo, como em um câmbio de verdade.",
                         "The car doesn't accelerate during this time, like in a real gearbox.",
                         "El coche no acelera durante ese tiempo, como en un cambio real.",
                         "La voiture n'accélère pas pendant ce temps, comme avec une vraie boîte."),

    # aba Ajustes: direção, centro e curvas
    "em_zero": ("desligado", "off", "desactivado", "désactivé"),
    "direcao": ("Direção", "Steering", "Dirección", "Direction"),
    "suavizacao": ("Suavização dos movimentos", "Movement smoothing", "Suavizado de los movimientos",
                   "Lissage des mouvements"),
    "suavizacao_dica": ("Tira tremores e trancos. Quanto maior, mais a direção demora a responder.",
                        "Removes jitter and jerks. The higher it is, the later the steering responds.",
                        "Quita temblores y tirones. Cuanto mayor, más tarda en responder la dirección.",
                        "Supprime tremblements et à-coups. Plus c'est haut, plus la direction réagit tard."),
    "folga": ("Compensação de folga", "Backlash compensation", "Compensación de holgura",
              "Compensation du jeu mécanique"),
    "folga_dica": ("Para volante com folga nas engrenagens: responde antes quando você inverte o lado.",
                   "For wheels with gear play: responds sooner when you change direction.",
                   "Para volantes con holgura en los engranajes: responde antes al cambiar de lado.",
                   "Pour les volants dont les engrenages ont du jeu : réagit plus tôt au changement de sens."),
    "sens_esquerda": ("Sensibilidade para a esquerda", "Sensitivity to the left",
                      "Sensibilidad hacia la izquierda", "Sensibilité vers la gauche"),
    "sens_direita": ("Sensibilidade para a direita", "Sensitivity to the right",
                     "Sensibilidad hacia la derecha", "Sensibilité vers la droite"),
    "sens_direita_dica": ("100% nos dois lados = normal. Maior = vira mais rápido para aquele lado.",
                          "100% on both sides = normal. Higher = steers faster to that side.",
                          "100% en ambos lados = normal. Mayor = gira más rápido hacia ese lado.",
                          "100 % des deux côtés = normal. Plus haut = braque plus vite de ce côté."),
    "sec_centro": ("Centro do volante", "Wheel center", "Centro del volante", "Centre du volant"),
    "centro_ajuste": ("Ajuste fino do centro", "Center fine-tuning", "Ajuste fino del centro",
                      "Réglage fin du centre"),
    "centro_ajuste_dica": (
        "Se o carro puxa para a direita, aumente. Se puxa para a esquerda, diminua.",
        "If the car pulls to the right, raise it. If it pulls to the left, lower it.",
        "Si el coche tira a la derecha, súbelo. Si tira a la izquierda, bájalo.",
        "Si la voiture tire à droite, augmentez. Si elle tire à gauche, baissez."),
    "centro_neutro": ("Área em que o volante conta como reto", "Range that counts as straight",
                      "Zona en la que el volante cuenta como recto", "Zone considérée comme droite"),
    "centro_neutro_dica": ("Graus para cada lado do centro que não viram nada.",
                           "Degrees to each side of the center that don't steer at all.",
                           "Grados a cada lado del centro que no giran nada.",
                           "Degrés de chaque côté du centre qui ne braquent pas."),
    "sec_curva": ("Curva personalizada", "Custom curve", "Curva personalizada", "Courbe personnalisée"),
    "curva_usar": ("Usar esta curva", "Use this curve", "Usar esta curva", "Utiliser cette courbe"),
    "curva_reta": ("Voltar à reta", "Reset to straight", "Volver a la recta", "Remettre droite"),
    "curva_direcao_dica": (
        "Arraste os pontos. Para a direita é o quanto você vira; para cima, o quanto o jogo recebe. "
        "Substitui a “Suavidade no centro”.",
        "Drag the points. Left to right is how far you turn; bottom to top is what the game gets. "
        "Replaces “Center smoothness”.",
        "Arrastra los puntos. Hacia la derecha es cuánto giras; hacia arriba, cuánto recibe el juego. "
        "Sustituye a la “Suavidad en el centro”.",
        "Faites glisser les points. Vers la droite : votre geste ; vers le haut : ce que reçoit le jeu. "
        "Remplace la « Douceur au centre »."),

    # aba Pedais
    "pedal_forca": ("Força do pedal", "Pedal strength", "Fuerza del pedal", "Force de la pédale"),
    "pedal_forca_dica": ("Multiplica o quanto você pisa. Com 150%, pisar 20% já vale 30%.",
                         "Multiplies how far you press. At 150%, pressing 20% counts as 30%.",
                         "Multiplica cuánto pisas. Con 150%, pisar un 20% ya vale un 30%.",
                         "Multiplie votre appui. À 150 %, appuyer à 20 % compte déjà pour 30 %."),
    "pedal_sensibilidade": ("Sensibilidade", "Sensitivity", "Sensibilidad", "Sensibilité"),
    "modelo_normal": ("Normal", "Normal", "Normal", "Normale"),
    "modelo_suave": ("Mais suave", "Softer", "Más suave", "Plus douce"),
    "modelo_sensivel": ("Mais sensível", "More sensitive", "Más sensible", "Plus sensible"),
    "modelo_muito": ("Muito sensível", "Very sensitive", "Muy sensible", "Très sensible"),
    "modelo_minha": ("Personalizada", "Custom", "Personalizada", "Personnalisée"),
    "pedal_resumo": (
        "Pisando 20%, o jogo recebe {a}%. Pisando 50%, recebe {b}%. O máximo, {topo}%, vem com {cheio}% "
        "do pedal.",
        "At 20% of the pedal the game gets {a}%. At 50%, {b}%. The maximum, {topo}%, comes at {cheio}% "
        "of the pedal.",
        "Pisando el 20%, el juego recibe {a}%. Con el 50%, {b}%. El máximo, {topo}%, llega con el "
        "{cheio}% del pedal.",
        "À 20 % de la pédale, le jeu reçoit {a} %. À 50 %, {b} %. Le maximum, {topo} %, arrive à "
        "{cheio} % de la pédale."),
    "pedal_sem": ("Este pedal ainda não foi calibrado: faça isso na aba Dirigir.",
                  "This pedal is not calibrated yet: do it in the Drive tab.",
                  "Este pedal aún no está calibrado: hazlo en la pestaña Conducir.",
                  "Cette pédale n'est pas encore calibrée : faites-le dans l'onglet Conduire."),
    "curva_pedal_dica": (
        "Arraste os pontos para fazer a sua própria curva: para a direita é o quanto você pisa; para cima, "
        "o quanto vale. A linha laranja é o que o jogo recebe, já com os outros ajustes.",
        "Drag the points to make your own curve: left to right is how far you press; bottom to top is what "
        "it counts for. The orange line is what the game gets, with the other settings included.",
        "Arrastra los puntos para hacer tu propia curva: hacia la derecha es cuánto pisas; hacia arriba, "
        "cuánto vale. La línea naranja es lo que recibe el juego, con los demás ajustes incluidos.",
        "Faites glisser les points pour créer votre courbe : vers la droite, votre appui ; vers le haut, sa "
        "valeur. La ligne orange est ce que reçoit le jeu, avec les autres réglages."),
    "pedal_marcha_dica": ("Com o câmbio manual ligado, o limite da marcha entra depois disto.",
                          "With the manual gearbox on, the gear's limit is applied after this.",
                          "Con el cambio manual activado, el límite de la marcha se aplica después de esto.",
                          "Avec la boîte manuelle, la limite de la vitesse s'applique après ceci."),
    "pedal_embreagem_dica": (
        "O câmbio considera a embreagem pisada quando ela passa de 50%. Com mais força, basta pisar menos.",
        "The gearbox counts the clutch as pressed above 50%. With more strength, a lighter press is enough.",
        "El cambio considera el embrague pisado cuando pasa del 50%. Con más fuerza, basta pisar menos.",
        "La boîte considère l'embrayage enfoncé au-delà de 50 %. Avec plus de force, un appui léger suffit."),
    "pedal_comeco": ("Ignorar o começo do pedal", "Ignore the start of the pedal",
                     "Ignorar el inicio del pedal", "Ignorer le début de la pédale"),
    "pedal_comeco_dica": ("Suba se o carro acelera ou freia só com o pé encostado.",
                          "Raise it if the car reacts when your foot is just resting on the pedal.",
                          "Súbelo si el coche reacciona con el pie solo apoyado en el pedal.",
                          "Augmentez si la voiture réagit quand le pied est juste posé sur la pédale."),
    "pedal_minimo": ("Já começar em", "Start straight at", "Empezar directamente en",
                     "Commencer directement à"),
    "pedal_minimo_dica": ("O menor valor enviado ao jogo. Suba se ele ignora as pisadas leves.",
                          "The smallest value sent to the game. Raise it if light presses are ignored.",
                          "El menor valor que se envía al juego. Súbelo si ignora las pisadas suaves.",
                          "La plus petite valeur envoyée au jeu. Augmentez s'il ignore les appuis légers."),
    "pedal_maximo": ("Chegar no máximo a", "Never go above", "Llegar como máximo a", "Ne pas dépasser"),
    "pedal_maximo_dica": ("Com o pedal no fundo. Baixe no freio se as rodas travam fácil.",
                          "With the pedal fully pressed. Lower it on the brake if the wheels lock easily.",
                          "Con el pedal a fondo. Bájalo en el freno si las ruedas se bloquean fácilmente.",
                          "Pédale à fond. Baissez-le pour le frein si les roues se bloquent facilement."),
    "pedal_normal": ("Voltar este pedal ao normal", "Reset this pedal", "Restablecer este pedal",
                     "Réinitialiser cette pédale"),

    # aba Força
    "em_auto": ("automática", "automatic", "automática", "automatique"),
    "forca_dica": (
        "Estes ajustes substituem os de força do programa do volante. Ele só precisa continuar instalado, "
        "porque o driver vem junto. Comece baixo e segure o volante.",
        "These replace the force settings in the wheel's software. It only has to stay installed, because "
        "the driver comes with it. Start low and hold the wheel.",
        "Estos ajustes sustituyen a los de fuerza del programa del volante. Solo tiene que seguir "
        "instalado, porque incluye el controlador. Empieza bajo y sujeta el volante.",
        "Ces réglages remplacent ceux du logiciel du volant. Il doit juste rester installé, car il "
        "contient le pilote. Commencez bas et tenez le volant."),
    "forca_testar": ("Testar por 10 segundos", "Test for 10 seconds", "Probar 10 segundos",
                     "Tester 10 secondes"),
    "forca_geral": ("Força geral", "Overall force", "Fuerza general", "Force générale"),
    "forca_geral_dica": ("Diminui todas as forças abaixo de uma vez.",
                         "Scales down all the forces below at once.",
                         "Reduce de una vez todas las fuerzas de abajo.",
                         "Réduit d'un coup toutes les forces ci-dessous."),
    "mola": ("Mola que puxa para o centro", "Spring that pulls to the center",
             "Muelle que tira hacia el centro", "Ressort qui ramène au centre"),
    "mola_dica": ("Faz o volante voltar sozinho para o meio.", "Makes the wheel return to the middle by itself.",
                  "Hace que el volante vuelva solo al medio.", "Fait revenir le volant tout seul au milieu."),
    "mola_volta": ("Mola quando o volante volta", "Spring when the wheel returns",
                   "Muelle cuando el volante vuelve", "Ressort quand le volant revient"),
    "mola_volta_dica": (
        "Leve para puxar, forte para voltar: quando você solta e o volante começa a voltar, a mola passa "
        "a ter esta força. Só vale se for maior que a mola de cima. Se o volante balançar sozinho, "
        "diminua esta força ou suba o peso do volante.",
        "Light to turn, strong to return: when you let go and the wheel starts to come back, the spring "
        "switches to this strength. It only works if it is higher than the spring above. If the wheel "
        "swings by itself, lower it or raise the wheel weight.",
        "Suave al girar, fuerte al volver: cuando sueltas y el volante empieza a volver, el muelle pasa a"
        " tener esta fuerza. Solo funciona si es mayor que el muelle de arriba. Si el volante oscila "
        "solo, bájala o sube el peso del volante.",
        "Léger pour tourner, fort pour revenir : quand vous lâchez et que le volant commence à revenir, "
        "le ressort passe à cette force. Ne marche que si elle dépasse celle du ressort ci-dessus. Si le "
        "volant oscille tout seul, baissez-la ou augmentez le poids du volant."),
    "mola_volta_graus": ("Quanto voltar para a mola ficar forte", "Return needed for the strong spring",
                         "Cuánto volver para el muelle fuerte", "Retour nécessaire pour le ressort fort"),
    "mola_volta_graus_dica": (
        "Quanto menor, mais cedo ela reage. Aumente se ela ficar forte sem você soltar. Em curvas menores "
        "que isso, ela não fica forte.",
        "The lower it is, the sooner it reacts. Raise it if the spring gets strong before you let go. In "
        "turns smaller than this, it doesn't get strong.",
        "Cuanto menor, antes reacciona. Auméntalo si el muelle se pone fuerte sin que sueltes. En curvas "
        "menores que esto, no se pone fuerte.",
        "Plus c'est bas, plus il réagit tôt. Augmentez si le ressort devient fort sans que vous lâchiez. "
        "Dans les virages plus petits, il ne devient pas fort."),
    "mola_firmeza": ("Firmeza da mola perto do centro", "Spring stiffness near the center",
                     "Firmeza del muelle cerca del centro", "Fermeté du ressort près du centre"),
    "mola_firmeza_dica": ("Quanto maior, menos você precisa virar para sentir a mola inteira.",
                          "The higher it is, the less you need to turn to feel the full spring.",
                          "Cuanto mayor, menos hay que girar para sentir todo el muelle.",
                          "Plus c'est haut, moins il faut tourner pour sentir tout le ressort."),
    "peso": ("Peso do volante", "Wheel weight", "Peso del volante", "Poids du volant"),
    "peso_dica": ("Segura mais quanto mais rápido você vira.", "Resists more the faster you turn.",
                  "Ofrece más resistencia cuanto más rápido giras.",
                  "Résiste d'autant plus que vous tournez vite."),
    "atrito": ("Atrito", "Friction", "Fricción", "Friction"),
    "atrito_dica": ("Segura igual em qualquer velocidade, até devagar.",
                    "Resists the same at any speed, even when turning slowly.",
                    "Ofrece la misma resistencia a cualquier velocidad, incluso despacio.",
                    "Résiste de la même façon à toute vitesse, même lentement."),
    "vibracao": ("Vibração do jogo no volante", "Game vibration on the wheel",
                 "Vibración del juego en el volante", "Vibration du jeu dans le volant"),
    "vibracao_dica": ("Quando o jogo manda o controle vibrar, o volante treme.",
                      "When the game makes the controller vibrate, the wheel shakes.",
                      "Cuando el juego hace vibrar el mando, el volante tiembla.",
                      "Quand le jeu fait vibrer la manette, le volant tremble."),
    "forca_sempre": ("Manter as forças com o volante desligado no app",
                     "Keep the forces while the wheel is off in the app",
                     "Mantener las fuerzas con el volante desactivado en la app",
                     "Garder les forces quand le volant est désactivé dans l'app"),
    "forca_sempre_dica": (
        "Para o volante não ficar solto a pé e nos menus. A vibração continua só ao dirigir. Desligue em "
        "jogos que usam o volante direto.",
        "So the wheel isn't loose on foot and in menus. Vibration still works only while driving. Turn it "
        "off in games that use the wheel directly.",
        "Para que el volante no quede suelto a pie y en los menús. La vibración sigue solo al conducir. "
        "Desactívalo en juegos que usan el volante directamente.",
        "Pour que le volant ne soit pas libre à pied et dans les menus. La vibration reste réservée à la "
        "conduite. Désactivez-le dans les jeux qui utilisent le volant directement."),
    "forca_nenhuma": ("Nenhuma força ligada", "No force turned on", "Ninguna fuerza activada",
                      "Aucune force activée"),
    "forca_parada": ("Esperando você ligar o volante no app", "Waiting for you to turn the wheel on in the app",
                     "Esperando a que actives el volante en la app",
                     "En attente : activez le volant dans l'app"),
    "forca_ok": ("O volante aceitou a força", "The wheel accepted the force",
                 "El volante aceptó la fuerza", "Le volant a accepté la force"),
    "forca_parte": ("Este volante não aceita: {nomes}", "This wheel doesn't accept: {nomes}",
                    "Este volante no acepta: {nomes}", "Ce volant n'accepte pas : {nomes}"),
    "forca_sem": ("Este volante não tem force feedback ou não aceita este efeito",
                  "This wheel has no force feedback or doesn't accept this effect",
                  "Este volante no tiene force feedback o no acepta este efecto",
                  "Ce volant n'a pas de retour de force ou n'accepte pas cet effet"),
    "forca_ocupado": ("Outro programa está controlando a força do volante. Tentando de novo...",
                      "Another program is controlling the wheel's force. Trying again...",
                      "Otro programa está controlando la fuerza del volante. Reintentando...",
                      "Un autre programme contrôle la force du volant. Nouvel essai..."),

    # aba Overlay
    "sec_mostrar": ("O que mostrar", "What to show", "Qué mostrar", "Quoi afficher"),
    "item_marcha": ("Marcha atual", "Current gear", "Marcha actual", "Vitesse engagée"),
    "item_acelerador": ("Acelerador", "Accelerator", "Acelerador", "Accélérateur"),
    "item_freio": ("Freio", "Brake", "Freno", "Frein"),
    "item_embreagem": ("Embreagem", "Clutch", "Embrague", "Embrayage"),
    "item_angulo": ("Ângulo do volante", "Wheel angle", "Ángulo del volante", "Angle du volant"),
    "item_volante": ("Volante girando", "Turning wheel", "Volante girando", "Volant animé"),
    "item_freio_mao": ("Luz do freio de mão", "Handbrake light", "Luz del freno de mano",
                       "Voyant du frein à main"),
    "item_recusada": ("Luz de troca recusada", "Refused shift light", "Luz de cambio rechazado",
                      "Voyant de vitesse refusée"),
    "item_ativo": ("Luz de volante ligado", "Wheel on light", "Luz de volante activado",
                   "Voyant de volant activé"),
    "item_latencia": ("Tempo de processamento", "Processing time", "Tiempo de procesamiento",
                      "Temps de traitement"),
    "sec_aparencia": ("Aparência", "Appearance", "Apariencia", "Apparence"),
    "overlay_tema": ("Tema", "Theme", "Tema", "Thème"),
    "tema_digital": ("Digital", "Digital", "Digital", "Numérique"),
    "tema_analogico": ("Analógico", "Analog", "Analógico", "Analogique"),
    "overlay_canto": ("Posição", "Position", "Posición", "Position"),
    "overlay_x": ("Posição na horizontal", "Horizontal position", "Posición horizontal",
                  "Position horizontale"),
    "overlay_y": ("Posição na vertical", "Vertical position", "Posición vertical", "Position verticale"),
    "overlay_tamanho": ("Tamanho", "Size", "Tamaño", "Taille"),
    "overlay_opacidade": ("Opacidade", "Opacity", "Opacidad", "Opacité"),
    "freio_de_mao": ("Botão do freio de mão no jogo", "The game's handbrake button",
                     "Botón del freno de mano en el juego", "Bouton du frein à main dans le jeu"),
    "freio_de_mao_dica": ("É o que acende a luz do freio de mão. No GTA V é o RB.",
                          "This is what turns the handbrake light on. In GTA V it is RB.",
                          "Es lo que enciende la luz del freno de mano. En GTA V es RB.",
                          "C'est ce qui allume le voyant du frein à main. Dans GTA V, c'est RB."),

    # aba Extras
    "auto_ligar": ("Ligar e desligar o volante sozinho", "Turn the wheel on and off automatically",
                   "Activar y desactivar el volante solo", "Activer et désactiver le volant automatiquement"),
    "auto_ligar_dica": (
        "Pisar no acelerador ou no freio liga. Andar com W, A, S, D ou com o analógico do controle, sem "
        "pisar em nada, desliga. A pé, um esbarrão no pedal também liga.",
        "Pressing the accelerator or brake turns it on. Moving with W, A, S, D or the controller's stick, "
        "with no pedal pressed, turns it off. On foot, bumping a pedal turns it on too.",
        "Pisar el acelerador o el freno lo activa. Moverte con W, A, S, D o con el stick del mando, sin "
        "pisar nada, lo desactiva. A pie, un roce en el pedal también lo activa.",
        "Appuyer sur l'accélérateur ou le frein l'active. Bouger avec W, A, S, D ou le stick de la "
        "manette, sans pédale enfoncée, le désactive. À pied, effleurer une pédale l'active aussi."),
    "piloto": ("Piloto automático", "Cruise control", "Control de crucero", "Régulateur de vitesse"),
    "piloto_dica": (
        "Segura o acelerador onde ele estiver. Freio, embreagem ou apertar de novo solta. Escolha uma "
        "tecla ou um botão:",
        "Holds the accelerator where it is. The brake, the clutch or pressing it again releases it. "
        "Choose a key or a button:",
        "Mantiene el acelerador donde esté. El freno, el embrague o pulsar otra vez lo suelta. Elige una "
        "tecla o un botón:",
        "Maintient l'accélérateur où il est. Le frein, l'embrayage ou un nouvel appui le relâche. "
        "Choisissez une touche ou un bouton :"),
    "piloto_em": ("piloto {n}%", "cruise {n}%", "crucero {n}%", "régulateur {n} %"),
    "tecla_piloto": ("Piloto automático: tecla", "Cruise control: key", "Control de crucero: tecla",
                     "Régulateur : touche"),
    "botao_piloto": ("Piloto automático: volante", "Cruise control: wheel", "Control de crucero: volante",
                     "Régulateur : volant"),
    "avisar_versao": ("Avisar quando sair uma versão nova", "Tell me when a new version is out",
                      "Avisarme cuando salga una versión nueva", "M'avertir quand une nouvelle version sort"),
    "avisar_versao_dica": ("Ao abrir, o app consulta a página dele no GitHub. Nada seu é enviado.",
                           "On startup, the app checks its GitHub page. Nothing of yours is sent.",
                           "Al abrir, la app consulta su página de GitHub. No se envía nada tuyo.",
                           "Au démarrage, l'app consulte sa page GitHub. Rien de personnel n'est envoyé."),
    "versao_nova": ("Baixar a versão {v}", "Get version {v}", "Descargar la versión {v}",
                    "Télécharger la version {v}"),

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
    "sec_teclado": ("Teclas do teclado", "Keyboard keys", "Teclas del teclado", "Touches du clavier"),
    "teclado": ("Botões do volante também apertam teclas", "Wheel buttons can press keyboard keys",
                "Los botones del volante también pulsan teclas",
                "Les boutons du volant appuient aussi sur des touches"),
    "teclado_dica": (
        "Escolha o botão e, ao lado, a tecla. Vale só com o volante ligado, e o botão deixa de ser do Xbox.",
        "Choose the button and, next to it, the key. Works only while the wheel is on, and the button stops "
        "being an Xbox one.",
        "Elige el botón y, al lado, la tecla. Solo vale con el volante activado, y el botón deja de ser de "
        "Xbox.",
        "Choisissez le bouton puis, à côté, la touche. Seulement quand le volant est activé ; le bouton "
        "n'est alors plus un bouton Xbox."),
    "tecla_espaco": ("Espaço", "Space", "Espacio", "Espace"),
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
