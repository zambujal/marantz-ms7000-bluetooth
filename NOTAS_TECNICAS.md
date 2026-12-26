**Português** · [Français](NOTAS_TECNICAS.fr.md)

# Notas técnicas

## CON5 da Marantz (8 vias, passo 1,0 mm)

| Pino | Sinal |
|---|---|
| 1 | 3,3 V |
| 2 | 5 V |
| 3, 4, 8 | massa |
| 5 | som (I²S, da placa RCA para a Marantz) |
| 6 | BCK |
| 7 | LRCK |

A Marantz gera os relógios. O ESP32 trabalha como escravo. O RCA passa por 1 kΩ e o ESP32 entra depois, com 33 Ω: quando o ESP32 solta o pino, passa o RCA.

É o truque das resistências do Spectrum entre a ULA e o Z80. Na plaquinha:

| | Valor | Função |
|---|---|---|
| R1 | 1 kΩ | deixa passar o RCA (o fraco) |
| R2 | 1 kΩ | o ESP32 escuta o RCA (GPIO 36) |
| R3, R4 | 100 Ω | o ESP32 lê os relógios sem os perturbar |
| R5 | 0 Ω | o ESP32 manda no som (o forte) |

GPIO 25 em saída: Bluetooth. Em entrada: RCA. Ao arrancar está em entrada, por isso o RCA toca mesmo sem programa.

## Fita do ecrã (10 vias, numeração da placa do ecrã)

| Pino | Sinal |
|---|---|
| 1 | ordem dos 12 V (não ligado) |
| 2 | SDA |
| 3 | SCL |
| 4 | reset |
| 5 | ordem do LED |
| 6, 10 | massa |
| 7 | 3,3 V |
| 8 | alimentação do PIC (não ligado) |
| 9 | 12 V (só ao ponto de medida) |

O ecrã responde no endereço I²C 0x3C. A Marantz manda o desenho mesmo sem resposta. O SCL vai a cerca de 700 kHz.

## Pinos do ESP32

| Função | GPIO |
|---|---|
| BCK / LRCK | 33 / 35 |
| som para a Marantz | 25 |
| escutar o RCA | 36 |
| SDA / SCL / reset do ecrã da Marantz | 21 / 22 / 39 |
| ordem do LED / LED azul (1 = aceso) | 13 / 32 |
| LCD: SCK, MOSI, CS, DC, RST | 18, 23, 5, 19, 4 |
| LCD: luz (0 = acesa) | 26 |
| WPS (0 = premido, sem pull-up interno) | 14 |

## LCD

Referências com o mesmo módulo: [hack-calc](https://github.com/adithya-in/hack-calc) e [forgeui-hw-st7789-284x76-wide](https://github.com/RTechAI/forgeui-hw-st7789-284x76-wide). Imagem desviada 82 colunas e 18 linhas. Confirmar no módulo real.

## Alimentação

O ESP32 e o LCD são alimentados pelos 5 V da CON5 (pino 2), através do díodo D1. Medido no aparelho: com o botão ON/STANDBY os 5 V continuam presentes e a Marantz gasta na mesma cerca de 7 W.

## Cuidados para o programa

- Com a Marantz desligada, SDA e SCL ficam em baixo: tentar arrancar o I²C até as linhas subirem.
- O volume da Marantz pode arrancar alto: começar o Bluetooth em silêncio e subir devagar.
- Parada no LINE IN, a Marantz passa a mostrar as horas: guardar a última fonte vista.
- Wi-Fi desligado em uso normal, ligado só para atualizar.

## Versões

- Placa do ESP32: **rev N**
- Plaquinha: **rev G**

Verificado em KiCad 7: tudo ligado e sem curtos. Ainda sem teste em placa real.
