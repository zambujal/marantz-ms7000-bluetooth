**Français** · [Português](TESTES.pt.md)

# Tests au multimètre

## Petite carte, seule et sans câbles

| Mesurer entre | Il faut lire |
|---|---|
| DA PLACA RCA broche 5 et MARANTZ CON5 broche 5 | 1 kΩ |
| ESP32 broche 5 et MARANTZ CON5 broche 5 | 0 Ω |
| ESP32 broche 1 et DA PLACA RCA broche 5 | 1 kΩ |
| ESP32 broche 6 et MARANTZ CON5 broche 6 | 100 Ω |
| ESP32 broche 7 et MARANTZ CON5 broche 7 | 100 Ω |
| Broche 1 et broche 3 (masse) | pas de liaison |
| Broche 2 et broche 3 (masse) | pas de liaison |

La broche 1 est celle qui a le point. **Ne pas suivre la numérotation de la fiche technique JST**, qui est inversée.

## Câbles

- À chaque bout : broche 1 avec broche 1, et ainsi de suite jusqu'à la 8. Inversé, le câble met le 3,3 V en court-circuit.

## Carte ESP32, encore sans l'ESP32

- 5V et GND : pas de court-circuit
- 3V3 et GND : pas de court-circuit

## Avant de brancher la nappe de l'écran pour de bon

1. Laisser **R5, R6, R7 et R8 non montées** et le pont **JP1 ouvert**.
2. Allumer la Marantz et mesurer au point **12V?** : il faut lire 12 V.
3. Si c'est bon, débrancher de la prise, monter les résistances et fermer JP1.
4. **Sinon, arrêter.** La nappe ou la prise sont à l'envers.
