[Français](MONTAGEM.md) · **Português**

# Montagem passo a passo

Aparelho **desligado da tomada**.

**Para não te perderes:** no aparelho, visto de trás, o LED e o ESP32 ficam em **baixo**, a ficha da fita em **cima à esquerda** e o USB para a **direita**. As letras da placa leem-se direitas ao contrário disto, com o LED para cima.

## 1. Plaquinha

1. Soldar as 5 resistências. **Não trocar a R1 com a R5**, senão o Bluetooth não se ouve em condições.

   | Peça | Valor | Escrito na peça |
   |---|---|---|
   | R1, R2 | 1 kΩ | 102 ou 1001 |
   | R3, R4 | 100 Ω | 101 ou 1000 |
   | R5 | 0 Ω | 0 ou 000 |

2. Soldar as 3 fichas iguais.
3. Fazer os testes da plaquinha em [TESTES.pt.md](TESTES.pt.md).

## 2. Placa do ESP32

1. Soldar as peças pequenas, todas do lado onde está escrito **"<< USB"**. A **R12 não se monta**.
2. Díodo D1: a risca vai para o lado escrito **RISCA (+5V)**.
3. Soldar a ficha da fita, tirada da placa velha: **CONTACTOS** para o lado do ESP32, **AZUL** para o lado oposto. Ela também cabe ao contrário, por isso confirmar duas vezes.
4. LED azul de 3 mm: a cabeça sai pelo lado do plástico. A perna **curta** vai para o furo **quadrado** (K).
5. Soldar as 3 fichas SH: **PLAQUINHA CON5** (8 pinos), **LCD** (8 pinos) e **WPS** (3 pinos). As filas de furos com os mesmos nomes ficam vazias, são reserva.
6. Soldar as duas barras de 19 pinos e cortar rentes as pontas do lado do plástico.
7. Aparafusar a placa ao plástico com os 4 parafusos de 2 mm.
8. **Programar e testar o ESP32 antes de o soldar.** Depois tapa 2 dos parafusos.
9. Pôr o ESP32 com o módulo virado para fora e o USB do lado da seta. Conferir os cantos: 5V com 5V, 3V3 com 3V3, CLK com CLK, GND com GND.

### Soldado ou com encaixe?

| | Altura total |
|---|---|
| Soldado nos pinos | cerca de 9 mm |
| Encaixe baixo de 5 mm, com o plástico preto dos pinos retirado | cerca de 11,5 mm |

A placa é a mesma nos dois casos.

![Vista de lado](imagens/altura_11mm_de_lado.png)

## 3. Ligar tudo

| De | Para |
|---|---|
| Cabo original das fichas RCA | plaquinha, **DA PLACA RCA** |
| Plaquinha, **MARANTZ CON5** | ficha CON5 da Marantz |
| Plaquinha, **ESP32** | placa do ESP32, ficha **PLAQUINHA CON5** |
| Placa do ESP32, ficha **WPS**, pino 1 | ponto TP64 da Marantz (fio soldado) |
| Placa do ESP32, ficha **LCD** | módulo do ecrã, pela ordem GND, 3V3, SCL, SDA, RES, DC, CS, BLK |
| Fita do ecrã da Marantz | ficha da fita (J2) |

Em todos os cabos, o **pino 1 liga ao pino 1**. Está marcado com um ponto e um "1".

Os cabos fazem-se com o kit de fios já cravados: meter cada contacto na ficha até dar **clique**, uma cor por pino, sempre pela mesma ordem.

A fila **PLACA OLED** fica vazia. Só serve se a ficha da fita não se aproveitar.
