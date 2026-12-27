<div align="center">

<img src="img/logo.svg" alt="" width="128">

# Virtual Wheel

[![versão](https://img.shields.io/github/v/release/GustQueiroz/virtual-wheel?label=vers%C3%A3o&color=2563eb)](https://github.com/GustQueiroz/virtual-wheel/releases/latest)
[![downloads](https://img.shields.io/github/downloads/GustQueiroz/virtual-wheel/total?label=downloads&color=ff7a1a)](https://github.com/GustQueiroz/virtual-wheel/releases)
[![testes](https://img.shields.io/github/actions/workflow/status/GustQueiroz/virtual-wheel/tests.yml?branch=main&label=testes)](https://github.com/GustQueiroz/virtual-wheel/actions/workflows/tests.yml)
[![licença](https://img.shields.io/github/license/GustQueiroz/virtual-wheel?label=licen%C3%A7a&color=0f1b3d)](../LICENSE)

[English](../README.md) · **Português** · [Español](README.es.md) · [Français](README.fr.md)

</div>

Transforme seu volante, os pedais e o câmbio em H em um controle de Xbox virtual. Jogue com volante em jogos
que não têm suporte a ele, com curva de direção ajustável, câmbio manual simulado, marcha na tela e presets
para compartilhar.

Foi pensado para jogos em que você dirige e também sai do carro, como GTA, Watch Dogs, Sleeping Dogs,
Cyberpunk 2077, Mafia, Saints Row e Just Cause. Ande a pé com mouse e teclado (ou com seu controle), aperte
uma tecla ao entrar no carro e dirija com o volante. Deve funcionar em qualquer jogo que aceite controle de
Xbox.

| Dirigir | Câmbio | Pedais |
|---|---|---|
| ![Aba Dirigir](img/drive.pt.png) | ![Aba Câmbio](img/gearbox.pt.png) | ![Aba Pedais](img/pedals.pt.png) |

## O que ele faz

- Direção, acelerador e freio graduais, com ajuste de giro, zona morta e curva.
- Uma tecla ou um botão do volante liga e desliga tudo sem sair do jogo.
- Câmbio manual de 2 a 7 marchas, com seu câmbio em H, com ou sem embreagem.
- Overlay por cima do jogo com a marcha e, se quiser, o volante, os pedais e luzes de aviso.
- Força e sensibilidade de cada pedal, e forças no volante: mola, peso, atrito e vibração.
- [Extras opcionais](#recursos-opcionais): curvas personalizadas, troca pelas borboletas, piloto automático,
  botões do volante como teclas e mais.
- Presets prontos para cada volante e os seus, que dá para compartilhar em arquivo.
- Volta sozinho se o volante ou o controle for desconectado e reconectado.
- Junta seu controle físico e o volante em um só controle.
- Tela em português, inglês, espanhol e francês.
- Um só `.exe`, sem nada para instalar além do driver.

## Volantes aceitos

A lista parte dos volantes que o City Car Driving aceita. O que muda de um para outro é a numeração dos
botões, a posição das marchas, o giro máximo e se tem embreagem.

| Volante | O que já vem pronto |
|---|---|
| Logitech G29, G920, G923 (PlayStation / Xbox) | Botões, marchas e giro |
| Logitech G25, G27 | Borboletas, marchas e giro. Ensine os outros botões |
| Logitech Driving Force GT; Thrustmaster T150, TMX, T248, T300 RS, TX, T500 RS; PXN V99 / V10 | Giro. Ensine os botões e as marchas uma vez |
| Fanatec, Moza, Simucube, Asetek, Cammus, Simagic, VRS e outros da Logitech, Thrustmaster e PXN | Reconhecido. Use o preset Universal e ensine os botões e as marchas |
| Qualquer outro volante | Escolha na aba **Ajustes** e use o preset Universal |

Todo volante precisa ter os pedais calibrados uma vez. **Até agora, só o G920 foi testado de verdade.**
Os outros números vêm dos fabricantes e de arquivos públicos, então avise se algo não bater.

## Requisitos

- Windows 10 ou 11 de 64 bits (testado no Windows 10).
- Um volante conectado por USB.
- [ViGEmBus](https://github.com/nefarius/ViGEmBus/releases/latest), o driver que cria o controle
  virtual. O autor arquivou o projeto: ele continua funcionando, mas não recebe mais atualizações.

## Instalação

1. Instale o ViGEmBus. Se ele faltar, o app avisa e abre a página oficial.
2. Baixe o instalador ou o `VirtualWheel.exe` avulso na [página de versões](../../../releases/latest).
3. Abra o Virtual Wheel e mexa no volante. As duas primeiras linhas devem ficar verdes.
4. Clique em **Calibrar** em cada pedal: aperte até o fundo e solte antes de a contagem acabar.
5. Na aba **Botões**, confira os botões do volante. Para trocar, clique e aperte o botão desejado.

O Windows pode avisar que o fornecedor é desconhecido, porque os arquivos não têm assinatura digital. Para
usar pelo código-fonte, instale o [Python 3.11 ou mais novo](https://www.python.org/downloads/) e abra o `Virtual Wheel.bat`.

## Como jogar

1. Abra o Virtual Wheel **antes** do jogo e deixe aberto (pode minimizar).
2. Ao entrar no carro, aperte **F7** ou o botão 11 do volante. Ao sair, aperte de novo.

Desligue o volante quando estiver a pé. No GTA V, por exemplo, o acelerador atiraria com a sua arma.

**Também usa controle físico?** Abra o Virtual Wheel primeiro e só depois conecte o controle. Assim o
virtual fica na primeira posição, a única que alguns jogos leem.

## Câmbio manual

Escolha a quantidade de marchas na aba **Câmbio** e ligue por lá ou com **F6**. A conta inclui a ré, que
é sempre a última posição: com 4 marchas, são 1ª, 2ª, 3ª e ré. Se uma posição do câmbio não responder,
clique no botão dela na tabela e engate a marcha para ensinar.

Cada marcha limita o acelerador. Estes são os valores iniciais, e você pode mudar:

| Marchas | 1ª | 2ª | 3ª | 4ª | 5ª | 6ª | Ré |
|---|---|---|---|---|---|---|---|
| 2 | 100% | | | | | | 100% |
| 3 | 40% | 100% | | | | | 100% |
| 4 | 20% | 40% | 100% | | | | 100% |
| 5 | 20% | 40% | 70% | 100% | | | 100% |
| 6 | 20% | 35% | 50% | 75% | 100% | | 100% |
| 7 | 15% | 30% | 45% | 60% | 80% | 100% | 100% |

- **Do ponto morto**, só entram a 1ª e a ré. Qualquer outra marcha é recusada, e o acelerador e o freio
  param de funcionar até você engatar a 1ª ou a ré.
- **De qualquer marcha**, dá para ir direto a qualquer outra. Cruzar o neutro no caminho não conta: a
  alavanca precisa ficar parada ali por 1 segundo (ajustável).
- **Com a opção de embreagem ligada**, a troca só vale com a embreagem pisada. Pisar nela também corta o
  acelerador.
- **Na ré**, os pedais se invertem: o acelerador anda para trás e o freio segura o carro.

A marcha atual aparece por cima do jogo: N é ponto morto, R é ré, e em vermelho é marcha recusada. Desligue ou
mude de lugar na aba **Overlay**. O jogo precisa estar em janela sem bordas.

## Recursos opcionais

Todos começam desligados. Enquanto você não mexer neles, o volante responde como se não existissem.

| Aba | Opção | O que faz |
|---|---|---|
| Ajustes | Suavização dos movimentos | Tira tremidas e saltos. Quanto maior, mais a direção demora a responder |
| Ajustes | Compensação de folga | Para volantes com folga nas engrenagens: responde antes quando você muda de lado |
| Ajustes | Sensibilidade para a esquerda / direita | Define a rapidez de cada lado |
| Ajustes | O app ajusta o giro do próprio volante | O volante trava no fim do giro que você escolher, sem abrir o G HUB. Só para o Logitech G920 e o G923 (Xbox) |
| Ajustes | Centro do volante | Ajuste fino do centro e área que conta como reto |
| Ajustes | Curva personalizada | Arraste cinco pontos para moldar a direção |
| Pedais | Força do pedal | Multiplica o quanto você pisa. Com 150%, 20% do freio já vale 30% |
| Pedais | Sensibilidade | Curvas prontas, da mais suave à muito sensível, ou arraste cinco pontos para fazer a sua |
| Pedais | Começo e limites | Ignora o começo do pedal, já começa em um valor ou nunca passa de outro |
| Força | Mola | Puxa o volante de volta para o centro, com força e firmeza próprias |
| Força | Mola quando o volante volta | Leve para puxar, forte para voltar: a mola fica mais forte quando você solta e o volante começa a voltar |
| Força | Peso e atrito | Deixam o volante mais pesado de girar |
| Força | Vibração do jogo no volante | O volante treme quando o jogo vibra o controle |
| Força | Manter as forças com o volante desligado | Para ele não ficar solto a pé e nos menus |
| Câmbio | Embreagem progressiva | A força do motor diminui conforme você pisa, em vez de cortar de uma vez |
| Câmbio | Trocar de marcha pelas borboletas | Substitui a alavanca. A ordem é ré, ponto morto, 1ª, 2ª e assim por diante |
| Câmbio | Tempo de cada troca de marcha | O carro não acelera enquanto a marcha está trocando |
| Botões | Botões do volante também apertam teclas | Até seis botões, para jogos com ações que só existem no teclado |
| Overlay | O que mostrar | Volante animado, ângulo, pedais, tempo de processamento e luzes de freio de mão, troca recusada e volante ligado. Dois temas, com tamanho, opacidade e posição |
| Extras | Ligar e desligar o volante sozinho | Pisar no acelerador ou no freio liga. Andar com W, A, S, D ou com o analógico do controle desliga |
| Extras | Piloto automático | Segura o acelerador onde está até você frear, pisar na embreagem ou apertar o botão de novo |

![Overlay nos dois temas](img/overlay.png)

A aba Força precisa de um volante com force feedback. Comece baixo, fique com as mãos no volante e use o botão de
teste para sentir sem abrir o jogo. Esses ajustes substituem os do programa do volante, como o G HUB. Ele só precisa
continuar instalado, porque o driver vem junto.

## Presets

- **Com ★**: vêm com o app, um para cada volante, todos em cima do mesmo ajuste realista. Para mudar um
  deles, use **Salvar como...**.
- **Os seus**: um para cada jogo ou carro.
- **Exportar...** e **Importar...** compartilham presets em arquivo. Preset de outro volante mantém seus botões.

## Ajustes

| Problema | O que mudar (aba Ajustes) |
|---|---|
| Preciso girar demais o volante | Diminua "Giro total para virar tudo" |
| O carro está nervoso | Aumente "Giro total" ou "Suavidade no centro" |
| Demora a responder no centro | Aumente "Compensar zona morta do jogo" |
| O carro puxa para um lado | Deixe o volante reto e clique em "Marcar centro" na aba Dirigir. Para acertos pequenos, use "Ajuste fino do centro" |
| A direção treme sozinha | Aumente um pouco a "Suavização dos movimentos" |
| Preciso pisar forte demais | Aumente a "Força do pedal" na aba Pedais |
| O freio trava fácil demais | Escolha uma sensibilidade mais suave ou diminua "Chegar no máximo a" do freio, na aba Pedais |

## Limitações

- **Sem force feedback de verdade.** O jogo acha que está falando com um controle, então só manda vibração, nunca
  a sensação da pista. O app consegue repassar essa vibração e somar mola, peso e atrito, que são iguais em qualquer
  situação.
- **Um aparelho USB por vez.** Pedais ou câmbio ligados ao PC com cabo próprio ainda não são lidos, só os que
  se conectam ao volante. São lidos os primeiros 32 botões.
- **Jogos online.** Sistemas anti-cheat podem não aceitar controles virtuais. Use online por sua conta e risco.
- **Teclas do teclado.** Se o jogo roda como administrador, o Windows só deixa os botões do volante apertarem
  teclas se o Virtual Wheel também rodar.
- **Comando em dobro.** Se o jogo também reconhecer o seu volante diretamente, desative o volante nas opções do jogo.

## Como funciona

```mermaid
flowchart LR
    A[Volante, pedais e câmbio] --> B[Virtual Wheel]
    C[Controle físico, opcional] --> B
    B --> D[Driver ViGEmBus]
    D --> E[Controle de Xbox 360 virtual]
    E --> F[Jogo]
```

O app não mexe nos arquivos nem na memória do jogo. Seus ajustes ficam em `config.json` e
`presets.json`, em `%APPDATA%\Virtual Wheel` ou, pelo código-fonte, na pasta do app. Ao abrir, o app pergunta
ao GitHub o número da última versão. Ele não envia nada sobre você, e dá para desligar isso na aba **Extras**.

## Como contribuir

Relatos de problemas, traduções e suporte a outros volantes são bem-vindos. Veja o
[CONTRIBUTING.md](../CONTRIBUTING.md) (em inglês) e o [histórico de versões](../CHANGELOG.md).

## Licença

[MIT](../LICENSE). O ViGEmBus é um projeto separado, com licença própria, e não está incluído aqui.

Este projeto não tem ligação com fabricantes de volantes, empresas de jogos, Microsoft ou Nefarius. Todas as
marcas pertencem aos seus donos.
