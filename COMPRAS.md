**Français** · [Português](COMPRAS.pt.md)

# Ce qu'il faut acheter

Ne pas commander les cartes avant la liste de vérifications du [README](README.md).

**Les cartes en une seule commande :** `placas/ENCOMENDAR_painel_marantz_gerbers.zip` réunit la grande carte et 2 petites cartes (79,9 × 54 mm, 2 couches, 1,6 mm). On les sépare le long des trous prédécoupés, puis on lime les bords. Avec ce fichier, les deux autres zips sont inutiles.

![Panneau](imagens/painel_lado_das_pecas.png)

## Carte ESP32

| Pièce | Quantité |
|---|---|
| ESP32-DEV-KIT-WROVER-IE (Waveshare) | 1 |
| Écran TFT 2,25", 76 × 284, ST7789, 8 broches (**3,3 V, jamais 5 V**) | 1 |
| Résistance 0805 : 33 Ω | 1 |
| Résistance 0805 : 100 Ω | 4 |
| Résistance 0805 : 330 Ω | 1 |
| Résistance 0805 : 1 kΩ | 5 |
| Résistance 0805 : 10 kΩ | 2 |
| Résistance 0805 : 470 kΩ | 1 |
| Condensateur 0805 : 100 nF | 3 |
| Condensateur 0805 : 10 nF | 1 |
| Condensateur 1206 : 22 µF, 10 V, 1,8 mm de haut au maximum | 1 |
| Diode B5819W, SOD-123 (**pas** de SS34, elle est trop haute) | 1 |
| Transistor AO3400A | 1 |
| LED bleue de 3 mm | 1 |
| Barrette de 19 broches mâles, pas de 2,54 mm (souvent livrée avec l'ESP32) | 2 |
| Prise JST BM08B-SRSS-TB (petite carte et LCD) | 2 |
| Prise JST BM03B-SRSS-TB (WPS) | 1 |
| Prise de la nappe ACES 50654-01041-001 | **déjà récupérée sur l'ancienne carte** |

## Petite carte

| Pièce | Quantité |
|---|---|
| Prise JST BM08B-SRSS-TB | 3 |
| Résistance 1206 : 1 kΩ | 2 |
| Résistance 1206 : 100 Ω | 2 |
| Résistance 1206 : 0 Ω | 1 |

## Câbles

| Câble | Quantité |
|---|---|
| JST SH 1,0 mm, 8 fils, 15 cm, connecteur **aux deux bouts** (petite carte vers CON5, petite carte vers ESP32) | 2 |
| JST SH 1,0 mm, 8 fils, connecteur **à un seul bout** (LCD) | 1 |
| JST SH 1,0 mm, 3 fils, connecteur **à un seul bout** (WPS) | 1 |
| Câble U.FL vers U.FL, 50 Ω (longueur à mesurer) | 1 |
| Fil fin de 28 ou 30 AWG | un peu |

Tous les câbles SH se font avec un kit de fils déjà sertis aux deux bouts, livré avec des boîtiers de 3 à 12 broches.

Mieux vaut acheter quelques pièces en plus : elles sont petites et se perdent.

## Le câble SH et la prise CON5

Les prises de la Marantz sont des ACES et les nôtres des JST. Les mesures correspondent, et DigiKey donne l'ACES 50228-0084N-001 comme remplaçante de la JST BM08B-SRSS-TB, et l'essai du 29/12/2026 l'a confirmé : **un connecteur JST SH à 8 broches entre dans la CON5 de la Marantz.**

Si un jour ce n'était pas le cas sur un autre appareil, il reste un plan B, sans toucher à la carte de la Marantz : couper en deux le câble d'origine des prises RCA. Le bout qui porte le connecteur blanc entre toujours dans la CON5 et ses fils se soudent sur **MARANTZ CON5**. L'autre moitié se soude sur **DA PLACA RCA**.

## Liste pour TME (à coller dans le Quick Buy)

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
