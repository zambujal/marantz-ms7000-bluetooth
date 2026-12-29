**Français** · [Português](README.pt.md)

# Marantz Consolette MS7000 : Bluetooth et nouvel écran

> ⚠️ **Avertissement : tensions dangereuses, aucune responsabilité de l'auteur**
>
> - Cet appareil fonctionne sur le **230 V du secteur**. Une erreur peut tuer ou provoquer un incendie.
> - L'alimentation reste chargée **même après avoir été débranchée de la prise**.
> - À l'intérieur, il y a aussi du 24 V, avec assez de courant pour brûler des pistes et des composants.
> - Travailler **toujours avec la fiche hors de la prise**. Sans habitude de la tension du secteur, il ne faut pas toucher à l'alimentation.
> - Ce projet est partagé pour ceux qui veulent s'en servir, **tel quel et sans aucune garantie**. L'auteur **décline toute responsabilité** pour les dommages aux personnes, à l'appareil ou à d'autres biens. Le suivre se fait à vos risques et périls.

Ce projet ajoute le **Bluetooth** et un **écran couleur** à une Marantz Consolette MS7000, sans rien casser de ce qu'elle fait déjà. D'origine, ce modèle **n'a pas le Bluetooth**. L'entrée RCA, l'AirPlay et la radio continuent de fonctionner.

> **État (26/12/2026) : les cartes sont dessinées, mais pas encore fabriquées ni testées. Le programme de l'ESP32 n'existe pas encore.** Ne rien commander avant d'avoir fait la [liste de vérifications](#avant-de-commander).

## L'idée, sans mots compliqués

- La Marantz a déjà une entrée pour brancher d'autres appareils : **LINE IN** (les prises RCA à l'arrière).
- On ajoute une petite carte (l'**ESP32**) qui reçoit la musique du téléphone par Bluetooth et la livre sur cette même entrée.
- L'écran d'origine est en panne. L'ESP32 « écoute » ce que la Marantz voulait afficher et le dessine sur le nouvel écran.

```mermaid
flowchart LR
  T[Téléphone] -- Bluetooth --> E[Carte ESP32]
  R[Entrées RCA] --> P[Petite carte]
  E <--> P
  P --> M[Marantz : amplificateur et haut-parleurs]
  M -- quoi afficher --> E
  E --> L[Nouvel écran]
```

## Comment on s'en servira

1. Sur la Marantz, choisir **LINE IN** : appuyer sur FUNCTION jusqu'à voir « Source », puis tourner le gros bouton.
2. S'il y a de la musique sur les prises RCA, on entend le RCA. **Quand le RCA se tait, le Bluetooth prend le relais tout seul.**
3. Appairer un téléphone : appuyer **3 fois** de suite sur le bouton **WPS**, à l'arrière.
4. Effacer tous les téléphones : 3 fois pour appairer puis, tout de suite après, **4 fois**.

*(C'est ce qui est prévu. Le programme reste à écrire.)*

## Ce qu'il y a ici

Les guides existent en français et en portugais. Les noms des fichiers et des dossiers sont restés en portugais. Les textes imprimés sur les cartes sont en portugais ; les guides français les citent tels quels, avec leur traduction.

| Fichier ou dossier | À quoi ça sert |
|---|---|
| [Réparation](REPARACAO.md) | **Réparer une Consolette :** les pannes, la résine de l'alimentation, l'écran qui se met en court-circuit et la nouvelle alimentation, sans jargon |
| [Montage](MONTAGEM.md) | Le montage pas à pas |
| [Achats](COMPRAS.md) | Ce qu'il faut acheter |
| [Tests](TESTES.md) | Ce qu'il faut mesurer avant de mettre le courant |
| [Notes techniques](NOTAS_TECNICAS.md) | Broches et signaux, pour les connaisseurs |
| `placas/` | Les cartes au format KiCad. Les fichiers `ENCOMENDAR_...zip` sont ceux qu'on envoie à l'usine |
| `imprimir/` | Feuille à l'échelle réelle, pour essayer en papier |
| `ferramentas/` | Programmes utilisés pour étudier l'appareil |

## Les deux cartes

**Carte ESP32** (55 × 54 mm) : elle se visse derrière l'écran, à la place de l'ancienne.

![Carte ESP32](imagens/kicad_lado_das_pecas.png)

**Petite carte** (22,9 × 22,6 mm) : elle se place au milieu du câble qui va des prises RCA à la Marantz. Le câble qui allait à la Marantz se branche d'abord ici.

![Petite carte](imagens/kicad_plaquinha_con5.png)

## Avant de commander

- [ ] Imprimer `imprimir/prova_papel_rev_N.pdf` à 100 % et l'essayer dans l'appareil
- [x] Un câble JST SH de 1,0 mm à 8 fils entre dans la prise CON5 de la Marantz (essayé le 29/12/2026 : compatible)
- [ ] L'écran est arrivé et les noms de ses 8 broches correspondent
- [ ] Les deux rangées de trous de la carte ESP32 sont à 25,4 mm l'une de l'autre
- [ ] Mesurer la pièce la plus haute de la carte ESP32 (la prise blanche de la batterie est peut-être la plus haute)

## Ce qu'on sait déjà de la panne

- **Alimentation d'origine :** en panne. La vieille colle, avec l'humidité, s'est mise à conduire le courant. Elle sera remplacée par une neuve de 24 V, RECOM RACM65S-24SK/277, achetée chez Bürklin (article 33C6388). Sa carte n'est pas encore dessinée. Plus de détails dans [Réparation](REPARACAO.md).
- **Écran d'origine :** l'OLED s'est mis en court-circuit (le verre n'est pas cassé). La nappe de l'OLED en panne reste **débranchée**.
- **Entrée RCA :** elle ne marchait pas parce que le petit câble de l'horloge (CON9) était cassé. Avec deux fils provisoires, elle a bien marché. Il manque le câble définitif, U.FL vers U.FL.
- **Veille :** avec le bouton ON/STANDBY, le son se coupe mais l'appareil consomme toujours environ 7 W et reste sur le réseau. Le débrancher de la prise pour les longues absences.

## Sécurité

- Débrancher **de la prise** avant toute intervention.
- L'alimentation travaille en 230 V. Même débranchée, ses condensateurs peuvent rester chargés.
- Inverser la broche 1 d'un câble peut griller la Marantz. Toujours vérifier au multimètre.

## Licence

Copyright 2026 Zambujal.

Ce projet est du matériel libre, sous licence **CERN-OHL-P v2** (permissive) : il peut être copié, modifié, fabriqué et vendu, à condition de conserver les mentions d'auteur et de licence. Le texte complet se trouve dans [LICENSE](LICENSE).

Il est fourni tel quel, **sans aucune garantie**. Le monter se fait à vos risques et périls, surtout pour la partie en 230 V.

Marantz et Consolette sont des marques de leurs propriétaires. Ce projet n'a aucun lien avec Marantz.
