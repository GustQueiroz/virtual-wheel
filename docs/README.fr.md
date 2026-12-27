<div align="center">

<img src="img/logo.svg" alt="" width="128">

# Virtual Wheel

[![version](https://img.shields.io/github/v/release/GustQueiroz/virtual-wheel?label=version&color=2563eb)](https://github.com/GustQueiroz/virtual-wheel/releases/latest)
[![téléchargements](https://img.shields.io/github/downloads/GustQueiroz/virtual-wheel/total?label=t%C3%A9l%C3%A9chargements&color=ff7a1a)](https://github.com/GustQueiroz/virtual-wheel/releases)
[![tests](https://img.shields.io/github/actions/workflow/status/GustQueiroz/virtual-wheel/tests.yml?branch=main&label=tests)](https://github.com/GustQueiroz/virtual-wheel/actions/workflows/tests.yml)
[![licence](https://img.shields.io/github/license/GustQueiroz/virtual-wheel?label=licence&color=0f1b3d)](../LICENSE)

[English](../README.md) · [Português](README.pt-BR.md) · [Español](README.es.md) · **Français**

</div>

Transformez votre volant, vos pédales et votre levier en H en manette Xbox virtuelle. Jouez au volant dans des
jeux qui ne le prennent pas en charge, avec une courbe de direction réglable, une boîte manuelle simulée, la
vitesse à l'écran et des profils à partager.

L'application a été pensée pour les jeux où l'on conduit et où l'on descend aussi de voiture, comme GTA, Watch
Dogs, Sleeping Dogs, Cyberpunk 2077, Mafia, Saints Row et Just Cause. Déplacez-vous à pied au clavier et à la
souris (ou à la manette), appuyez sur une touche en montant en voiture et conduisez au volant. Tout jeu qui
accepte une manette Xbox devrait fonctionner.

| Conduire | Boîte | Pédales |
|---|---|---|
| ![Onglet Conduire](img/drive.fr.png) | ![Onglet Boîte](img/gearbox.fr.png) | ![Onglet Pédales](img/pedals.fr.png) |

## Fonctionnalités

- Direction, accélérateur et frein progressifs, avec réglage de la rotation, de la zone morte et de la courbe.
- Une touche ou un bouton du volant active et désactive le tout sans quitter le jeu.
- Boîte manuelle de 2 à 7 vitesses, avec votre levier en H, avec ou sans embrayage.
- Overlay par-dessus le jeu avec la vitesse et, si vous voulez, le volant, les pédales et des voyants.
- Force et sensibilité de chaque pédale, et forces dans le volant : ressort, poids, friction et vibration.
- [Options en plus](#fonctions-facultatives) : courbes personnalisées, palettes, régulateur de vitesse, boutons du
  volant comme touches du clavier, etc.
- Profils tout prêts pour chaque volant et les vôtres, à partager sous forme de fichiers.
- Reprend tout seul si le volant ou la manette est débranché puis rebranché.
- Combine votre manette physique et le volant en une seule manette.
- Interface en français, anglais, portugais et espagnol.
- Un seul `.exe`, rien d'autre à installer que le pilote.

## Volants pris en charge

La liste part des volants pris en charge par City Car Driving. Ce qui change de l'un à l'autre : le numéro des
boutons, la position des vitesses, la rotation maximale et la présence d'un embrayage.

| Volant | Ce qui est prêt |
|---|---|
| Logitech G29, G920, G923 (PlayStation / Xbox) | Boutons, vitesses et rotation |
| Logitech G25, G27 | Palettes, vitesses et rotation. Apprenez les autres boutons |
| Logitech Driving Force GT; Thrustmaster T150, TMX, T248, T300 RS, TX, T500 RS; PXN V99 / V10 | Rotation. Apprenez les boutons et les vitesses une fois |
| Fanatec, Moza, Simucube, Asetek, Cammus, Simagic, VRS et d'autres Logitech, Thrustmaster et PXN | Reconnu. Utilisez le profil Universal et apprenez les boutons et les vitesses |
| Tout autre volant | Choisissez-le dans l'onglet **Réglages** et utilisez le profil Universal |

Les pédales sont à calibrer une fois sur chaque volant. **À ce jour, seul le G920 a été testé en vrai.** Les
autres numéros viennent des fabricants et de fichiers publics : signalez-nous tout écart.

## Configuration requise

- Windows 10 ou 11, 64 bits (testé sous Windows 10).
- Un volant branché en USB.
- [ViGEmBus](https://github.com/nefarius/ViGEmBus/releases/latest), le pilote qui crée la manette
  virtuelle. Son auteur a archivé le projet : il fonctionne toujours, mais ne reçoit plus de mises à jour.

## Installation

1. Installez ViGEmBus. S'il manque, l'application vous prévient et ouvre la page officielle.
2. Téléchargez l'installateur ou le `VirtualWheel.exe` seul sur la [page des versions](../../../releases/latest).
3. Ouvrez Virtual Wheel et bougez le volant. Les deux premières lignes doivent passer au vert.
4. Cliquez sur **Calibrer** pour chaque pédale : appuyez à fond et relâchez avant la fin du décompte.
5. Dans l'onglet **Boutons**, vérifiez les boutons du volant. Pour en changer un, cliquez puis appuyez sur
   le bouton voulu.

Windows peut signaler un éditeur inconnu, car les fichiers n'ont pas de signature numérique. Pour utiliser le
code source, installez [Python 3.11 ou plus récent](https://www.python.org/downloads/) et ouvrez `Virtual Wheel.bat`.

## Jouer

1. Ouvrez Virtual Wheel **avant** le jeu et laissez-le ouvert (vous pouvez le réduire).
2. En montant en voiture, appuyez sur **F7** ou sur le bouton 11 du volant. Appuyez à nouveau en descendant.

Désactivez le volant quand vous êtes à pied. Dans GTA V, par exemple, l'accélérateur ferait tirer votre arme.

**Vous utilisez aussi une manette physique ?** Ouvrez d'abord Virtual Wheel, puis branchez la manette. La
manette virtuelle prend ainsi la première place, la seule que lisent certains jeux.

## Boîte manuelle

Choisissez le nombre de vitesses dans l'onglet **Boîte** et activez-la là ou avec **F6**. Le
total comprend la marche arrière, toujours en dernière position : 4 vitesses donnent 1re, 2e, 3e et marche
arrière. Si une position du levier ne répond pas, cliquez sur son bouton dans le tableau et engagez la
vitesse pour l'apprendre.

Chaque vitesse limite l'accélérateur. Voici les valeurs de départ, que vous pouvez modifier :

| Vitesses | 1re | 2e | 3e | 4e | 5e | 6e | Marche arrière |
|---|---|---|---|---|---|---|---|
| 2 | 100% | | | | | | 100% |
| 3 | 40% | 100% | | | | | 100% |
| 4 | 20% | 40% | 100% | | | | 100% |
| 5 | 20% | 40% | 70% | 100% | | | 100% |
| 6 | 20% | 35% | 50% | 75% | 100% | | 100% |
| 7 | 15% | 30% | 45% | 60% | 80% | 100% | 100% |

- **Depuis le point mort**, seules la 1re et la marche arrière s'engagent. Toute autre vitesse est refusée,
  et l'accélérateur et le frein cessent de fonctionner jusqu'à ce que vous engagiez la 1re ou la marche arrière.
- **Depuis n'importe quelle vitesse**, vous pouvez passer directement à une autre. Traverser le point mort ne
  compte pas : le levier doit y rester 1 seconde (réglable).
- **Avec l'option d'embrayage activée**, le changement ne compte que si l'embrayage est enfoncé. Appuyer
  dessus coupe aussi l'accélérateur.
- **En marche arrière**, les pédales s'inversent : l'accélérateur recule et le frein retient la voiture.

La vitesse actuelle s'affiche par-dessus le jeu : N pour le point mort, R pour la marche arrière, en rouge si elle
est refusée. Masquez-la ou déplacez-la dans l'onglet **Overlay**. Le jeu doit être en fenêtré sans bordure.

## Fonctions facultatives

Toutes sont désactivées au départ. Tant que vous n'y touchez pas, le volant réagit comme si elles n'existaient pas.

| Onglet | Option | Ce qu'elle fait |
|---|---|---|
| Réglages | Lissage des mouvements | Supprime tremblements et à-coups. Plus c'est haut, plus la direction réagit tard |
| Réglages | Compensation du jeu mécanique | Pour les volants dont les engrenages ont du jeu : réagit plus tôt au changement de sens |
| Réglages | Sensibilité vers la gauche / droite | Règle la rapidité de chaque côté |
| Réglages | L'app règle la rotation du volant | Le volant se bloque à la rotation choisie, sans ouvrir G HUB. Seulement pour les Logitech G920 et G923 (Xbox) |
| Réglages | Centre du volant | Réglage fin du centre et zone considérée comme droite |
| Réglages | Courbe personnalisée | Faites glisser cinq points pour façonner la direction |
| Pédales | Force de la pédale | Multiplie votre appui. À 150 %, 20 % du frein compte déjà pour 30 % |
| Pédales | Sensibilité | Courbes toutes prêtes, de la plus douce à la très sensible, ou faites glisser cinq points pour créer la vôtre |
| Pédales | Début et limites | Ignore le début de la pédale, commence directement à une valeur ou n'en dépasse jamais une autre |
| Force | Ressort | Ramène le volant au centre, avec sa propre force et sa propre fermeté |
| Force | Ressort quand le volant revient | Léger pour tourner, fort pour revenir : le ressort devient plus fort quand vous lâchez et que le volant commence à revenir |
| Force | Poids et friction | Rendent le volant plus lourd à tourner |
| Force | Vibration du jeu dans le volant | Le volant tremble quand le jeu fait vibrer la manette |
| Force | Garder les forces quand le volant est désactivé | Pour qu'il ne soit pas libre à pied et dans les menus |
| Boîte | Embrayage progressif | La puissance baisse à mesure que vous appuyez, au lieu d'être coupée d'un coup |
| Boîte | Changer avec les palettes | Remplace le levier. L'ordre est marche arrière, point mort, 1re, 2e, etc. |
| Boîte | Durée de chaque changement de vitesse | La voiture n'accélère pas pendant le changement |
| Boutons | Les boutons du volant appuient aussi sur des touches | Jusqu'à six boutons, pour les jeux dont certaines actions n'existent qu'au clavier |
| Overlay | Quoi afficher | Volant animé, angle, pédales, temps de traitement et voyants de frein à main, de vitesse refusée et de volant activé. Deux thèmes, avec taille, opacité et position |
| Extras | Activer et désactiver le volant automatiquement | Appuyer sur l'accélérateur ou le frein l'active. Bouger avec W, A, S, D ou le stick de la manette le désactive |
| Extras | Régulateur de vitesse | Maintient l'accélérateur où il est jusqu'à ce que vous freiniez, débrayiez ou appuyiez de nouveau |

![Overlay dans les deux thèmes](img/overlay.png)

L'onglet Force demande un volant à retour de force. Commencez bas, gardez les mains sur le volant et utilisez le bouton
de test pour le sentir sans ouvrir de jeu. Ces réglages remplacent ceux du logiciel du volant, comme G HUB. Il doit
juste rester installé, car il contient le pilote.

## Profils

- **Avec ★** : fournis avec l'application, un par volant, tous basés sur le même réglage réaliste. Pour en
  modifier un, utilisez **Enregistrer sous...**.
- **Les vôtres** : un par jeu ou par voiture.
- **Exporter...** et **Importer...** partagent les profils en fichiers. Le profil d'un autre volant garde vos boutons.

## Réglages

| Problème | Que changer (onglet Réglages) |
|---|---|
| Je dois trop tourner le volant | Baissez « Rotation totale pour braquer à fond » |
| La voiture est nerveuse | Augmentez « Rotation totale » ou « Douceur au centre » |
| Réaction tardive au centre | Augmentez « Compenser la zone morte du jeu » |
| La voiture tire d'un côté | Remettez le volant droit et cliquez sur « Définir le centre » dans l'onglet Conduire. Pour de petites corrections, utilisez « Réglage fin du centre » |
| La direction tremble toute seule | Augmentez un peu le « Lissage des mouvements » |
| Je dois appuyer trop fort | Augmentez la « Force de la pédale » dans l'onglet Pédales |
| Le frein bloque trop facilement | Choisissez une sensibilité plus douce ou baissez « Ne pas dépasser » pour le frein, dans l'onglet Pédales |

## Limites

- **Pas de vrai retour de force.** Le jeu croit parler à une manette : il n'envoie que des vibrations, jamais les
  sensations de la route. L'application peut transmettre ces vibrations et ajouter ressort, poids et friction, qui sont
  les mêmes dans toutes les situations.
- **Un seul appareil USB à la fois.** Les pédales ou le levier branchés au PC avec leur propre câble ne sont pas
  encore lus, seulement ceux reliés au volant. Seuls les 32 premiers boutons sont lus.
- **Jeux en ligne.** Les systèmes anti-triche peuvent refuser les manettes virtuelles. En ligne, c'est à vos
  risques.
- **Touches du clavier.** Si le jeu tourne en administrateur, Windows ne laisse les boutons du volant appuyer sur
  des touches que si Virtual Wheel l'est aussi.
- **Double commande.** Si le jeu détecte aussi votre volant directement, désactivez le volant dans ses options.

## Fonctionnement

```mermaid
flowchart LR
    A[Volant, pédales et levier] --> B[Virtual Wheel]
    C[Manette physique, facultative] --> B
    B --> D[Pilote ViGEmBus]
    D --> E[Manette Xbox 360 virtuelle]
    E --> F[Jeu]
```

L'application ne touche ni aux fichiers ni à la mémoire du jeu. Vos réglages restent dans `config.json` et
`presets.json`, dans `%APPDATA%\Virtual Wheel` ou, avec le code source, dans le dossier de l'application. À son
ouverture, l'application demande à GitHub le numéro de la dernière version. Elle n'envoie rien sur vous, et vous
pouvez désactiver cette vérification dans l'onglet **Extras**.

## Contribuer

Les signalements de bugs, les traductions et la prise en charge d'autres volants sont les bienvenus. Voir
[CONTRIBUTING.md](../CONTRIBUTING.md) (en anglais) et l'[historique des versions](../CHANGELOG.md).

## Licence

[MIT](../LICENSE). ViGEmBus est un projet distinct, avec sa propre licence, et n'est pas inclus ici.

Ce projet n'est affilié à aucun fabricant de volants, ni à aucun éditeur de jeux, ni à Microsoft ou Nefarius.
Toutes les marques appartiennent à leurs propriétaires.
