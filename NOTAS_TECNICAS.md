**Français** · [Português](NOTAS_TECNICAS.pt.md)

# Notes techniques

## CON5 de la Marantz (8 voies, pas de 1,0 mm)

| Broche | Signal |
|---|---|
| 1 | 3,3 V |
| 2 | 5 V |
| 3, 4, 8 | masse |
| 5 | son (I²S, de la carte RCA vers la Marantz) |
| 6 | BCK |
| 7 | LRCK |

La Marantz génère les horloges. L'ESP32 travaille en esclave. Le RCA passe par 1 kΩ et l'ESP32 arrive après, avec 33 Ω : quand l'ESP32 relâche la broche, c'est le RCA qui passe.

C'est l'astuce des résistances du Spectrum entre l'ULA et le Z80. Sur la petite carte :

| | Valeur | Rôle |
|---|---|---|
| R1 | 1 kΩ | laisse passer le RCA (le faible) |
| R2 | 1 kΩ | l'ESP32 écoute le RCA (GPIO 36) |
| R3, R4 | 100 Ω | l'ESP32 lit les horloges sans les perturber |
| R5 | 0 Ω | l'ESP32 impose le son (le fort) |

GPIO 25 en sortie : Bluetooth. En entrée : RCA. Au démarrage il est en entrée, donc le RCA marche même sans programme.

## Nappe de l'écran (10 voies, numérotation de la carte de l'écran)

| Broche | Signal |
|---|---|
| 1 | commande du 12 V (non reliée) |
| 2 | SDA |
| 3 | SCL |
| 4 | reset |
| 5 | commande de la LED |
| 6, 10 | masse |
| 7 | 3,3 V |
| 8 | alimentation du PIC (non reliée) |
| 9 | 12 V (seulement vers le point de mesure) |

L'écran répond à l'adresse I²C 0x3C. La Marantz envoie le dessin même sans réponse. Le SCL tourne à environ 700 kHz.

## Broches de l'ESP32

| Fonction | GPIO |
|---|---|
| BCK / LRCK | 33 / 35 |
| son vers la Marantz | 25 |
| écoute du RCA | 36 |
| SDA / SCL / reset de l'écran de la Marantz | 21 / 22 / 39 |
| commande de la LED / LED bleue (1 = allumée) | 13 / 32 |
| LCD : SCK, MOSI, CS, DC, RST | 18, 23, 5, 19, 4 |
| LCD : rétroéclairage (0 = allumé) | 26 |
| WPS (0 = appuyé, sans pull-up interne) | 14 |

## LCD

Références avec le même module : [hack-calc](https://github.com/adithya-in/hack-calc) et [forgeui-hw-st7789-284x76-wide](https://github.com/RTechAI/forgeui-hw-st7789-284x76-wide). Image décalée de 82 colonnes et 18 lignes. À confirmer sur le module réel.

## Alimentation

L'ESP32 et le LCD sont alimentés par le 5 V de la CON5 (broche 2), à travers la diode D1. Mesuré sur l'appareil : avec le bouton ON/STANDBY, le 5 V reste présent et la Marantz consomme toujours environ 7 W.

## Précautions pour le programme

- Marantz éteinte, SDA et SCL restent à l'état bas : réessayer de démarrer l'I²C jusqu'à ce que les lignes remontent.
- Le volume de la Marantz peut démarrer fort : commencer le Bluetooth en silence et monter doucement.
- Arrêtée sur LINE IN, la Marantz finit par afficher l'heure : garder en mémoire la dernière source vue.
- Wi-Fi coupé en usage normal, allumé seulement pour les mises à jour.

## Versions

- Carte ESP32 : **rev N**
- Petite carte : **rev G**

Vérifié dans KiCad 7 : tout est relié, sans court-circuit. Pas encore de test sur une vraie carte.
