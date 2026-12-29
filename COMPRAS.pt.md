[Français](COMPRAS.md) · **Português**

# O que comprar

Não encomendar as placas antes da lista de verificações do [README](README.pt.md).

**Placas numa só encomenda:** `placas/ENCOMENDAR_painel_marantz_gerbers.zip` junta a placa grande e 2 plaquinhas (79,9 × 54 mm, 2 camadas, 1,6 mm). Partem-se pelo picotado e limam-se as bordas. Quem o usar não precisa dos outros dois zips.

![Painel](imagens/painel_lado_das_pecas.png)

## Placa do ESP32

| Peça | Quantidade |
|---|---|
| ESP32-DEV-KIT-WROVER-IE (Waveshare) | 1 |
| Ecrã TFT 2,25", 76 × 284, ST7789, 8 pinos (**3,3 V, nunca 5 V**) | 1 |
| Resistência 0805: 33 Ω | 1 |
| Resistência 0805: 100 Ω | 4 |
| Resistência 0805: 330 Ω | 1 |
| Resistência 0805: 1 kΩ | 5 |
| Resistência 0805: 10 kΩ | 2 |
| Resistência 0805: 470 kΩ | 1 |
| Condensador 0805: 100 nF | 3 |
| Condensador 0805: 10 nF | 1 |
| Condensador 1206: 22 µF, 10 V, até 1,8 mm de altura | 1 |
| Díodo B5819W, SOD-123 (**não** usar SS34, é alto demais) | 1 |
| Transístor AO3400A | 1 |
| LED azul de 3 mm | 1 |
| Barra de 19 pinos macho, passo 2,54 mm (costuma vir com o ESP32) | 2 |
| Ficha JST BM08B-SRSS-TB (plaquinha e LCD) | 2 |
| Ficha JST BM03B-SRSS-TB (WPS) | 1 |
| Ficha da fita ACES 50654-01041-001 | **já tirada da placa velha** |

## Plaquinha

| Peça | Quantidade |
|---|---|
| Ficha JST BM08B-SRSS-TB | 3 |
| Resistência 1206: 1 kΩ | 2 |
| Resistência 1206: 100 Ω | 2 |
| Resistência 1206: 0 Ω | 1 |

## Cabos

| Cabo | Quantidade |
|---|---|
| JST SH 1,0 mm, 8 fios, 15 cm, ficha **nas duas pontas** (plaquinha à CON5, plaquinha ao ESP32) | 2 |
| JST SH 1,0 mm, 8 fios, ficha **numa ponta** (LCD) | 1 |
| JST SH 1,0 mm, 3 fios, ficha **numa ponta** (WPS) | 1 |
| Cabo U.FL para U.FL, 50 Ω (comprimento por medir) | 1 |
| Fio fino de 28 ou 30 AWG | um pouco |

Os cabos SH saem todos de um kit de fios já cravados nas duas pontas, com fichas de 3 a 12 pinos.

Convém comprar umas peças a mais: são pequenas e perdem-se.

## O cabo SH e a ficha CON5

As fichas da Marantz são ACES e as nossas JST. As medidas batem, e a DigiKey dá a ACES 50228-0084N-001 como substituta da JST BM08B-SRSS-TB, e o ensaio de 29/12/2026 confirmou: **uma ficha JST SH de 8 pinos entra na CON5 da Marantz.**

Se um dia não der noutro aparelho, há um plano B, sem mexer na placa da Marantz: cortar ao meio o cabo original das fichas RCA. A ponta com a ficha branca continua a entrar na CON5 e os fios dela soldam-se em **MARANTZ CON5**. A outra metade solda-se em **DA PLACA RCA**.

## Lista para a TME (colar no Quick Buy)

```
BM08B-SRSS-TB 7
BM03B-SRSS-TB 2
CL31A226KAHNNNE 2
1N5819HW-7-F 5
AO3400A 10
CL21B104KBCNNNC 10
CC0805KRX7R9BB103 10
L-934QBC-D 3
SMD0805-33R-1% 100
SMD0805-100R-1% 100
SMD0805-330R-1% 100
SMD0805-1K-1% 100
SMD0805-10K-1% 100
SMD0805-470K-1% 100
SMD1206-1K-1% 100
SMD1206-100R-1% 100
SMD1206-0R 100
```
