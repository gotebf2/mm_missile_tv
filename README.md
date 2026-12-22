# mm_missile_tv

Módulo do [ModManager](https://github.com/Jdar2/modmanager) para **Battlefield 2** que detecta autoclique (macro) no míssil TV dos helicópteros, avisa o jogador e, se você quiser, kicka.

*ModManager module for Battlefield 2 servers. It detects autoclick macros on the helicopter TV missile, warns the player and can optionally kick. Messages and documentation are in Portuguese.*

## Como funciona

No míssil TV, cada clique dá um novo alvo ao míssil. A macro mais comum é uma linha extra no `Controls.con` do jogador (`c_GIOk` com `0.0334`), que clica sozinha a cada 33 ms.

O servidor não consegue ler esse arquivo, então o módulo olha o efeito dele: grava a trajetória do míssil e mede o intervalo entre as correções. Com a macro, elas acontecem quase sempre a cada 2 tiques do servidor. Na mão, o intervalo é maior e irregular.

O módulo não altera nenhum arquivo nem arma do jogo.

## Instalação

1. Copie `admin/modules/mm_missile_tv.py` para a pasta `admin/modules/` do servidor.
2. Adicione ao `mods/bf2/settings/modmanager.con`:
   ```
   modmanager.loadModule "mm_missile_tv"
   mm_missile_tv.action 1
   ```
3. Reinicie o servidor e confira com `rcon missiletv status`.

Por padrão (`action 0`) o módulo **só registra**. Comece com `action 1` por alguns dias antes de ligar o kick.

## Configuração

O ModManager só aceita números inteiros e textos entre aspas.

| Opção | Padrão | O que faz |
|---|---|---|
| `action` | `0` | `0` só registra, `1` avisa, `2` avisa e kicka |
| `allowRanked` | `0` | `1` permite avisar e kickar em servidor ranked |
| `publicWarnings` | `1` | `1` todos veem os avisos, `0` só o jogador. O kick é sempre público |
| `kickAtWarning` | `3` | em qual aviso acontece o kick |
| `kickDelay` | `5` | segundos entre a mensagem e o kick |
| `alertFlights` | `3` | pontos para o primeiro aviso. Cada voo marcado vale 1, e um voo com sinal forte vale 2 |
| `nextFlights` | `2` | pontos para cada aviso seguinte |
| `strongTwos` | `10` | intervalos de 2 tiques para o voo contar como sinal forte |
| `autoclickRun` | `8` | intervalos pares seguidos para marcar um voo |
| `autoclickTwos` | `4` | quantos deles precisam ser de exatamente 2 tiques |
| `logFile` | `"mm_missile_tv3.csv"` | resumo de cada míssil. `""` desliga |
| `trackFile` | `""` | trajetória completa. Cresce rápido, use só para testes |

As demais opções estão explicadas no início do arquivo `.py`.

## Comandos rcon

| Comando | O que mostra |
|---|---|
| `rcon missiletv status` | estado do módulo |
| `rcon missiletv report` | resumo por jogador |
| `rcon missiletv player <nome>` | últimos voos de um jogador |
| `rcon missiletv templates` | projéteis no ar, útil para achar nomes em mods |
| `rcon missiletv reset` | apaga o histórico |

## Limitações

Leia antes de ligar o kick.

- **Testado com um só jogador**, com ping de cerca de 40, no AH-1Z e no Z-10. De 31 tiros com macro, 27 foram marcados. De 19 tiros no clique normal, nenhum. Parte desses tiros foi usada para calibrar.
- **Clique manual muito rápido ainda não foi testado.** Em simulação, a partir de uns 14 cliques por segundo ele pode parecer macro.
- Autocliques com outro ritmo podem não ser detectados.
- O BF2 não informa ao Python quem disparou. O módulo usa o artilheiro mais próximo e, se houver dúvida entre dois helicópteros, não acusa ninguém.
- A contagem de avisos zera quando o servidor reinicia.

Um voo marcado não prova nada sozinho. Trate os avisos como indício, não como prova.

## Compatibilidade

Battlefield 2 1.5 com ModManager. Escrito para o Python 2.3 embutido no jogo.

## Licença

[MIT](LICENSE)
