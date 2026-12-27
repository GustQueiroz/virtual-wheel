<div align="center">

<img src="img/logo.svg" alt="" width="128">

# Virtual Wheel

[![versión](https://img.shields.io/github/v/release/GustQueiroz/virtual-wheel?label=versi%C3%B3n&color=2563eb)](https://github.com/GustQueiroz/virtual-wheel/releases/latest)
[![descargas](https://img.shields.io/github/downloads/GustQueiroz/virtual-wheel/total?label=descargas&color=ff7a1a)](https://github.com/GustQueiroz/virtual-wheel/releases)
[![pruebas](https://img.shields.io/github/actions/workflow/status/GustQueiroz/virtual-wheel/tests.yml?branch=main&label=pruebas)](https://github.com/GustQueiroz/virtual-wheel/actions/workflows/tests.yml)
[![licencia](https://img.shields.io/github/license/GustQueiroz/virtual-wheel?label=licencia&color=0f1b3d)](../LICENSE)

[English](../README.md) · [Português](README.pt-BR.md) · **Español** · [Français](README.fr.md)

</div>

Convierte tu volante, los pedales y la palanca en H en un mando de Xbox virtual. Usa el volante en juegos que
no lo admiten, con curva de dirección ajustable, cambio manual simulado, marcha en pantalla y perfiles para
compartir.

Se pensó para juegos en los que conduces y también bajas del coche, como GTA, Watch Dogs, Sleeping Dogs,
Cyberpunk 2077, Mafia, Saints Row y Just Cause. Muévete a pie con ratón y teclado (o con tu mando), pulsa una
tecla al subir al coche y conduce con el volante. Debería funcionar en cualquier juego que acepte un mando de
Xbox.

| Conducir | Cambio | Pedales |
|---|---|---|
| ![Pestaña Conducir](img/drive.es.png) | ![Pestaña Cambio](img/gearbox.es.png) | ![Pestaña Pedales](img/pedals.es.png) |

## Qué hace

- Dirección, acelerador y freno graduales, con ajuste de giro, zona muerta y curva.
- Una tecla o un botón del volante lo activa y desactiva todo sin salir del juego.
- Cambio manual de 2 a 7 marchas, con tu palanca en H, con o sin embrague.
- Overlay sobre el juego con la marcha y, si quieres, el volante, los pedales y luces de aviso.
- Fuerza y sensibilidad de cada pedal, y fuerzas en el volante: muelle, peso, fricción y vibración.
- [Extras opcionales](#funciones-opcionales): curvas personalizadas, cambio con las levas, control de crucero,
  botones del volante como teclas y más.
- Perfiles listos para cada volante y los tuyos, que puedes compartir en archivos.
- Vuelve solo si el volante o el mando se desconecta y se conecta de nuevo.
- Une tu mando físico y el volante en un solo mando.
- Interfaz en español, inglés, portugués y francés.
- Un solo `.exe`, sin nada más que instalar aparte del controlador.

## Volantes compatibles

La lista parte de los volantes que admite City Car Driving. Lo que cambia entre ellos es la numeración de los
botones, la posición de las marchas, el giro máximo y si hay embrague.

| Volante | Qué viene listo |
|---|---|
| Logitech G29, G920, G923 (PlayStation / Xbox) | Botones, marchas y giro |
| Logitech G25, G27 | Levas, marchas y giro. Enseña los demás botones |
| Logitech Driving Force GT; Thrustmaster T150, TMX, T248, T300 RS, TX, T500 RS; PXN V99 / V10 | Giro. Enseña los botones y las marchas una vez |
| Fanatec, Moza, Simucube, Asetek, Cammus, Simagic, VRS y otros de Logitech, Thrustmaster y PXN | Reconocido. Usa el perfil Universal y enseña los botones y las marchas |
| Cualquier otro volante | Elígelo en la pestaña **Ajustes** y usa el perfil Universal |

En todos hay que calibrar los pedales una vez. **Por ahora, solo el G920 se ha probado de verdad.** Los demás
números vienen de los fabricantes y de archivos públicos, así que avisa si algo no coincide.

## Requisitos

- Windows 10 u 11 de 64 bits (probado en Windows 10).
- Un volante conectado por USB.
- [ViGEmBus](https://github.com/nefarius/ViGEmBus/releases/latest), el controlador que crea el mando
  virtual. Su autor archivó el proyecto: sigue funcionando, pero ya no recibe actualizaciones.

## Instalación

1. Instala ViGEmBus. Si falta, la aplicación avisa y abre la página oficial.
2. Descarga el instalador o el `VirtualWheel.exe` suelto en la [página de versiones](../../../releases/latest).
3. Abre Virtual Wheel y mueve el volante. Las dos primeras líneas deben ponerse verdes.
4. Haz clic en **Calibrar** en cada pedal: písalo hasta el fondo y suéltalo antes de que termine la cuenta.
5. En la pestaña **Botones**, revisa los botones del volante. Para cambiar uno, haz clic y pulsa el que quieras.

Windows puede avisar de que el editor es desconocido, porque los archivos no tienen firma digital. Para usar el
código fuente, instala [Python 3.11 o posterior](https://www.python.org/downloads/) y abre `Virtual Wheel.bat`.

## Cómo jugar

1. Abre Virtual Wheel **antes** que el juego y déjalo abierto (puedes minimizarlo).
2. Al subir al coche, pulsa **F7** o el botón 11 del volante. Al bajar, púlsalo otra vez.

Desactiva el volante cuando vayas a pie. En GTA V, por ejemplo, el acelerador dispararía tu arma.

**¿También usas un mando físico?** Abre primero Virtual Wheel y conecta el mando después. Así el virtual
ocupa la primera posición, la única que leen algunos juegos.

## Cambio manual

Elige el número de marchas en la pestaña **Cambio** y actívalo ahí o con **F6**. La cuenta incluye la
marcha atrás, que siempre es la última posición: con 4 marchas, son 1.ª, 2.ª, 3.ª y marcha atrás. Si una
posición de la palanca no responde, haz clic en su botón en la tabla y engrana la marcha para enseñarla.

Cada marcha limita el acelerador. Estos son los valores iniciales, y puedes cambiarlos:

| Marchas | 1.ª | 2.ª | 3.ª | 4.ª | 5.ª | 6.ª | Marcha atrás |
|---|---|---|---|---|---|---|---|
| 2 | 100% | | | | | | 100% |
| 3 | 40% | 100% | | | | | 100% |
| 4 | 20% | 40% | 100% | | | | 100% |
| 5 | 20% | 40% | 70% | 100% | | | 100% |
| 6 | 20% | 35% | 50% | 75% | 100% | | 100% |
| 7 | 15% | 30% | 45% | 60% | 80% | 100% | 100% |

- **Desde punto muerto** solo entran la 1.ª y la marcha atrás. Cualquier otra se rechaza, y el acelerador
  y el freno dejan de funcionar hasta que engranes la 1.ª o la marcha atrás.
- **Desde cualquier marcha** puedes ir directamente a cualquier otra. Cruzar el punto muerto no cuenta: la
  palanca tiene que quedarse ahí 1 segundo (ajustable).
- **Con la opción de embrague activada**, el cambio solo vale con el embrague pisado. Pisarlo también corta
  el acelerador.
- **En marcha atrás** los pedales se invierten: el acelerador va hacia atrás y el freno detiene el coche.

La marcha actual aparece sobre el juego: N es punto muerto, R es marcha atrás, y en rojo es una marcha rechazada.
Desactívala o cámbiala de sitio en la pestaña **Overlay**. El juego debe estar en ventana sin bordes.

## Funciones opcionales

Todas empiezan desactivadas. Mientras no las toques, el volante responde como si no existieran.

| Pestaña | Opción | Qué hace |
|---|---|---|
| Ajustes | Suavizado de los movimientos | Quita temblores y saltos. Cuanto más alto, más tarda en responder la dirección |
| Ajustes | Compensación de holgura | Para volantes con holgura en los engranajes: responde antes cuando cambias de lado |
| Ajustes | Sensibilidad hacia la izquierda / derecha | Define la rapidez de cada lado |
| Ajustes | La app ajusta el giro del propio volante | El volante se detiene al final del giro que elijas, sin abrir G HUB. Solo para el Logitech G920 y el G923 (Xbox) |
| Ajustes | Centro del volante | Ajuste fino del centro y zona que cuenta como recto |
| Ajustes | Curva personalizada | Arrastra cinco puntos para dar forma a la dirección |
| Pedales | Fuerza del pedal | Multiplica cuánto pisas. Con 150%, el 20% del freno ya vale un 30% |
| Pedales | Sensibilidad | Curvas listas, de la más suave a la muy sensible, o arrastra cinco puntos para hacer la tuya |
| Pedales | Inicio y límites | Ignora el inicio del pedal, empieza directamente en un valor o nunca pasa de otro |
| Fuerza | Muelle | Devuelve el volante al centro, con su propia fuerza y firmeza |
| Fuerza | Muelle cuando el volante vuelve | Suave al girar, fuerte al volver: el muelle se vuelve más fuerte cuando sueltas y el volante empieza a volver |
| Fuerza | Peso y fricción | Hacen que cueste más girar el volante |
| Fuerza | Vibración del juego en el volante | El volante tiembla cuando el juego hace vibrar el mando |
| Fuerza | Mantener las fuerzas con el volante desactivado | Para que no quede suelto a pie y en los menús |
| Cambio | Embrague progresivo | La fuerza del motor baja a medida que pisas, en vez de cortarse de golpe |
| Cambio | Cambiar con las levas | Sustituye a la palanca. El orden es marcha atrás, punto muerto, 1.ª, 2.ª, etc. |
| Cambio | Tiempo de cada cambio de marcha | El coche no acelera mientras se cambia de marcha |
| Botones | Los botones del volante también pulsan teclas | Hasta seis botones, para juegos con acciones que solo existen en el teclado |
| Overlay | Qué mostrar | Volante animado, ángulo, pedales, tiempo de proceso y luces de freno de mano, cambio rechazado y volante activado. Dos temas, con tamaño, opacidad y posición |
| Extras | Activar y desactivar el volante solo | Pisar el acelerador o el freno lo activa. Moverte con W, A, S, D o con el stick del mando lo desactiva |
| Extras | Control de crucero | Mantiene el acelerador donde está hasta que frenes, pises el embrague o pulses el botón otra vez |

![Overlay en los dos temas](img/overlay.png)

La pestaña Fuerza necesita un volante con force feedback. Empieza bajo, no sueltes el volante y usa el botón de prueba
para sentirlo sin abrir un juego. Estos ajustes sustituyen a los del programa del volante, como G HUB. Solo tiene que
seguir instalado, porque incluye el controlador.

## Perfiles

- **Con ★**: vienen con la aplicación, uno para cada volante, todos sobre el mismo ajuste realista. Para
  cambiar uno, usa **Guardar como...**.
- **Los tuyos**: uno para cada juego o coche.
- **Exportar...** e **Importar...** comparten perfiles en archivos. Un perfil de otro volante mantiene tus botones.

## Ajustes

| Problema | Qué cambiar (pestaña Ajustes) |
|---|---|
| Tengo que girar demasiado el volante | Baja "Giro total para girar al máximo" |
| El coche está nervioso | Sube "Giro total" o "Suavidad en el centro" |
| Tarda en responder en el centro | Sube "Compensar la zona muerta del juego" |
| El coche se va hacia un lado | Pon el volante recto y haz clic en "Fijar centro" en la pestaña Conducir. Para correcciones pequeñas, usa "Ajuste fino del centro" |
| La dirección tiembla sola | Sube un poco el "Suavizado de los movimientos" |
| Tengo que pisar demasiado fuerte | Sube la "Fuerza del pedal" en la pestaña Pedales |
| El freno se bloquea con facilidad | Elige una sensibilidad más suave o baja "Llegar como máximo a" del freno, en la pestaña Pedales |

## Limitaciones

- **Sin force feedback real.** El juego cree que habla con un mando, así que solo envía vibración, nunca la
  sensación de la carretera. La aplicación puede pasar esa vibración al volante y añadir muelle, peso y fricción, que
  son iguales en cualquier situación.
- **Un dispositivo USB a la vez.** Los pedales o la palanca conectados al PC con su propio cable aún no se leen,
  solo los que se conectan al volante. Se leen los primeros 32 botones.
- **Juegos en línea.** Los sistemas antitrampas pueden no aceptar mandos virtuales. Úsalo en línea bajo tu
  responsabilidad.
- **Teclas del teclado.** Si el juego se ejecuta como administrador, Windows solo deja que los botones del volante
  pulsen teclas si Virtual Wheel también lo hace.
- **Entrada doble.** Si el juego también detecta tu volante directamente, desactiva el volante en sus opciones.

## Cómo funciona

```mermaid
flowchart LR
    A[Volante, pedales y palanca] --> B[Virtual Wheel]
    C[Mando físico, opcional] --> B
    B --> D[Controlador ViGEmBus]
    D --> E[Mando de Xbox 360 virtual]
    E --> F[Juego]
```

La aplicación no toca los archivos ni la memoria del juego. Tus ajustes se guardan en `config.json` y
`presets.json`, en `%APPDATA%\Virtual Wheel` o, con el código fuente, en la carpeta de la aplicación. Al abrirse,
la aplicación pregunta a GitHub el número de la última versión. No envía nada sobre ti, y puedes desactivarlo en
la pestaña **Extras**.

## Cómo contribuir

Se agradecen los informes de errores, las traducciones y el soporte para otros volantes. Consulta
[CONTRIBUTING.md](../CONTRIBUTING.md) (en inglés) y el [historial de versiones](../CHANGELOG.md).

## Licencia

[MIT](../LICENSE). ViGEmBus es un proyecto aparte, con su propia licencia, y no se incluye aquí.

Este proyecto no está afiliado a fabricantes de volantes, empresas de juegos, Microsoft ni Nefarius. Todas las
marcas pertenecen a sus propietarios.
