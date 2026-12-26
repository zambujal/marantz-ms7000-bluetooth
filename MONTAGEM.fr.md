[Português](MONTAGEM.md) · **Français**

# Montage pas à pas

Appareil **débranché de la prise**.

**Pour s'y retrouver :** dans l'appareil, vu de l'arrière, la LED et l'ESP32 sont en **bas**, la prise de la nappe en **haut à gauche** et l'USB vers la **droite**. Les textes de la carte se lisent à l'endroit dans l'autre sens, avec la LED en haut.

Les textes imprimés sur les cartes sont en portugais. Ils sont cités ici tels quels.

## 1. Petite carte

1. Souder les 5 résistances. **Ne pas intervertir R1 et R5**, sinon le Bluetooth s'entend mal.

   | Pièce | Valeur | Marquage |
   |---|---|---|
   | R1, R2 | 1 kΩ | 102 ou 1001 |
   | R3, R4 | 100 Ω | 101 ou 1000 |
   | R5 | 0 Ω | 0 ou 000 |

2. Souder les 3 prises identiques.
3. Faire les tests de la petite carte décrits dans [TESTES.fr.md](TESTES.fr.md).

## 2. Carte ESP32

1. Souder les petites pièces, toutes du côté où il est écrit **« << USB »**. La **R12 ne se monte pas**.
2. Diode D1 : le trait va du côté marqué **RISCA (+5V)** (« trait »).
3. Souder la prise de la nappe, récupérée sur l'ancienne carte : **CONTACTOS** (contacts) vers l'ESP32, **AZUL** (bleu) du côté opposé. Elle entre aussi à l'envers, donc vérifier deux fois.
4. LED bleue de 3 mm : la tête sort du côté du plastique. La patte **courte** va dans le trou **carré** (K).
5. Souder les 3 prises SH : **PLAQUINHA CON5** (8 broches), **LCD** (8 broches) et **WPS** (3 broches). Les rangées de trous qui portent les mêmes noms restent vides : c'est une réserve.
6. Souder les deux barrettes de 19 broches et couper les pointes à ras du côté du plastique.
7. Visser la carte sur le plastique avec les 4 vis de 2 mm.
8. **Programmer et tester l'ESP32 avant de le souder.** Ensuite, il recouvre 2 des vis.
9. Poser l'ESP32 avec le module vers l'extérieur et l'USB du côté de la flèche. Vérifier les coins : 5V avec 5V, 3V3 avec 3V3, CLK avec CLK, GND avec GND.

### Soudé ou sur support ?

| | Hauteur totale |
|---|---|
| Soudé sur les broches | environ 9 mm |
| Support bas de 5 mm, en retirant le plastique noir des broches | environ 11,5 mm |

La carte est la même dans les deux cas.

![Vue de côté](imagens/altura_11mm_de_lado.png)

## 3. Tout brancher

| De | Vers |
|---|---|
| Câble d'origine des prises RCA | petite carte, **DA PLACA RCA** (« de la carte RCA ») |
| Petite carte, **MARANTZ CON5** | prise CON5 de la Marantz |
| Petite carte, **ESP32** | carte ESP32, prise **PLAQUINHA CON5** |
| Carte ESP32, prise **WPS**, broche 1 | point TP64 de la Marantz (fil soudé) |
| Carte ESP32, prise **LCD** | module de l'écran, dans l'ordre GND, 3V3, SCL, SDA, RES, DC, CS, BLK |
| Nappe de l'écran de la Marantz | prise de la nappe (J2) |

Sur tous les câbles, la **broche 1 va sur la broche 1**. Elle est repérée par un point et un « 1 ».

Les câbles se font avec le kit de fils déjà sertis : enfoncer chaque contact dans le boîtier jusqu'au **clic**, une couleur par broche, toujours dans le même ordre.

La rangée **PLACA OLED** reste vide. Elle ne sert que si la prise de la nappe n'est pas récupérable.
