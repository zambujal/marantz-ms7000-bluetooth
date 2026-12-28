[Português](REPARACAO.md) · **Français**

# Réparer une Marantz Consolette MS7000

> ⚠️ **Avertissement : tensions dangereuses, aucune responsabilité de l'auteur**
>
> - Cet appareil fonctionne sur le **230 V du secteur**. Une erreur peut tuer ou provoquer un incendie.
> - L'alimentation reste chargée **même après avoir été débranchée de la prise**.
> - À l'intérieur, il y a aussi du 24 V, avec assez de courant pour brûler des pistes et des composants.
> - Travailler **toujours avec la fiche hors de la prise**. Sans habitude de la tension du secteur, il ne faut pas toucher à l'alimentation.
> - Ce projet est partagé pour ceux qui veulent s'en servir, **tel quel et sans aucune garantie**. L'auteur **décline toute responsabilité** pour les dommages aux personnes, à l'appareil ou à d'autres biens. Le suivre se fait à vos risques et périls.

Guide pour ceux qui ont une Consolette en panne et veulent la remettre en marche. Il est écrit sans jargon technique. Il raconte ce qui est tombé en panne sur cet appareil, comment on l'a trouvé et ce qu'on a remplacé.

> **État au 26/12/2026 :** les pannes sont trouvées et les pièces achetées. Il reste à monter la nouvelle alimentation et à faire fabriquer les cartes du Bluetooth. Ce guide est mis à jour au fur et à mesure.

## Les symptômes et les causes

Cet appareil avait trois pannes. Aucune ne touchait les haut-parleurs ni l'amplificateur.

| Symptôme | Cause | Solution |
|---|---|---|
| **Ne s'allume pas, aucun signe de vie** | L'alimentation est en panne | Alimentation neuve (voir plus bas) |
| **Écran éteint**, mais la lumière bleue s'allume | L'écran OLED est en panne : il s'est mis en court-circuit | Écran neuf, ou l'écran couleur de ce projet (voir plus bas) |
| **Entrée RCA (LINE IN) muette** | Un petit câble interne très fin était cassé | Câble neuf, avec des fiches U.FL aux deux bouts |

Si la vôtre ne s'allume pas, **commencez par l'alimentation**. C'est la panne la plus probable et la plus facile à confirmer.

## La résine qui abîme l'alimentation

L'**alimentation** est la pièce qui transforme le 230 V de la prise en 24 V, la tension dont l'appareil a besoin. C'est une carte à part, dans un boîtier en plastique.

À l'usine, les plus grosses pièces de l'alimentation ont été fixées avec une **résine jaune** (une colle), pour qu'elles ne bougent pas pendant le transport. Neuve, cette résine est claire et ne conduit pas l'électricité.

Le problème vient avec les années :

1. Avec la chaleur de l'alimentation, la résine **fonce** : elle passe du jaune clair au brun.
2. Vieillie, elle **absorbe l'humidité de l'air**.
3. Humide, elle **se met à conduire le courant** entre les pièces qu'elle touche, et elle attaque le métal des pattes et des pistes.

Dans la partie de l'alimentation qui travaille en 230 V, cela finit en court-circuit. C'est ce qui s'est passé ici : l'alimentation a grillé, avec un claquement.

**Comment la reconnaître :** des taches jaunâtres ou brunes, dures, autour des condensateurs et des bobines. Plus elle est foncée, plus c'est grave.

**Où on la trouve encore :** sur cet appareil, la même résine tient aussi quelques câbles près des prises de la carte principale. Mieux vaut l'enlever là aussi.

**Comment l'enlever :** appareil débranché de la prise, gratter avec un cure-dent ou une spatule en plastique, puis nettoyer le reste à l'alcool isopropylique. Pas d'outil métallique sur les pistes.

## L'écran qui se met en court-circuit

L'écran d'origine est un petit **OLED** étroit (RiTdisplay RGC24128022WR001, 128 × 22 points ; pièce Marantz 924173100200S).

Sur cet appareil, l'OLED s'est mis en **court-circuit** sur son alimentation 12 V. Le verre n'est pas cassé : de l'extérieur l'écran a l'air intact, mais il ne s'allume pas.

**Comment le reconnaître :** l'écran reste tout noir, mais la **lumière bleue** du logo s'allume, car elle a sa propre alimentation. L'appareil marche quand même, il n'affiche simplement rien.

**Que faire :**

- **Débrancher la nappe de l'OLED en panne** de la petite carte de l'écran (prise CN1) et la laisser débranchée. Le court-circuit est ainsi écarté.
- L'OLED ne se répare pas. Les pièces autour de lui ont été mesurées et étaient en bon état.
- **Écran d'origine neuf :** on l'a trouvé en vente chez pieces-electro.com, référence H153189, à 57,90 €, sur commande.
- **Ou l'écran couleur de ce projet :** un LCD de 2,25" qui tient au même endroit et coûte moins cher. Il a besoin de la carte ESP32, qui « écoute » ce que la Marantz voulait afficher et le dessine sur le nouvel écran.

## Le changement d'alimentation

**Comment confirmer que c'est l'alimentation.** Elle ne fournit qu'une chose à l'appareil : du 24 V. Une fois débranchée, et la carte principale alimentée en 24 V par une autre source, l'appareil a démarré, s'est connecté au réseau et a joué de la musique. Preuve que le reste était en bon état.

**Les options.**

| | Alimentation d'origine | Nouvelle alimentation, celle qui a été choisie |
|---|---|---|
| Marque et modèle | Marantz, pièce 924639100700M | **RECOM RACM65S-24SK/277** |
| Tension de sortie | 24 V | 24 V |
| Courant | 2,7 A | 2,71 A |
| Tension de la prise | 100 à 240 V | 100 à 240 V |
| Construction | carte ouverte, avec la résine | bloc fermé et scellé |
| Fusible | sur la carte | dans le bloc |
| Délai | 7 à 8 semaines | quelques jours |

La nouvelle alimentation fournit la même tension et le même courant : l'appareil ne voit pas la différence. Une autre alimentation de **24 V et au moins 2,7 A** qui tient à cet emplacement convient aussi.

Si vous achetez la pièce d'origine, enlevez la résine des zones critiques avant de la monter, pour que la panne ne revienne pas.

**Où elle a été achetée.** Chez **Bürklin** (buerklin.com), un magasin d'électronique allemand, sous la référence d'article **33C6388**.

**Comment elle se monte.** À la place de l'ancienne, dans le boîtier en plastique d'origine. Elle se relie au cordon secteur d'un côté et à la prise blanche à 6 broches de la carte principale (X1) de l'autre : 3 broches pour le +24 V et 3 pour la masse. De l'extérieur on ne voit rien.

> **Attention :** l'alimentation travaille en 230 V. Cet appareil n'a pas de fil de terre, donc le 230 V doit rester bien isolé de la tôle. Sans habitude de la tension du secteur, mieux vaut demander à quelqu'un qui en a.

## Ce que ce modèle n'a pas

**Il n'a pas le Bluetooth.** La Consolette est sortie d'usine avec seulement l'AirPlay, la radio Internet, l'USB, la station d'accueil iPod et l'entrée RCA. Sans appareil Apple, il n'y a pas de moyen simple de jouer la musique du téléphone. Dans ce projet, c'est nous qui ajoutons le Bluetooth, avec une nouvelle carte.

**Il n'a presque plus de support.** C'est un modèle ancien, et cela se voit :

- L'application « Marantz Consolette » pour Android n'est plus mise à jour depuis 2021 (version 1.0.4). Ici, on n'a pas réussi à la faire fonctionner.
- Sans l'application, on ne peut pas changer les 6 radios enregistrées sur les boutons.
- Les pièces d'origine sont longues à obtenir : 7 à 8 semaines pour l'alimentation.

**Ce qui a été fait pour contourner cela :**

- Le Bluetooth et le nouvel écran ne dépendent plus de l'application ni des pièces Marantz.
- Le dossier `ferramentas/` contient un programme, `radio_marantz.py`, qui ouvre une page sur l'ordinateur pour choisir des radios et les faire jouer sur la Marantz.
- Ce guide et les plans des cartes restent ici, pour ceux qui en auront besoin.

## Ce que ce projet ajoute

- **Le Bluetooth**, pour jouer la musique du téléphone sans fil.
- **Un nouvel écran en couleur**, à la place de l'ancien, qui affiche la même chose : la source choisie, le volume, l'heure.

Ce que l'appareil faisait déjà ne change pas : AirPlay, radio Internet, USB, station d'accueil iPod et entrée RCA. Les détails sont dans le [README](README.fr.md).

## Comment utiliser le Bluetooth

1. Choisir la source **LINE IN** : appuyer sur **FUNCTION** jusqu'à voir « Source », puis tourner le gros bouton.
2. Si quelque chose joue sur les prises RCA, c'est cela qu'on entend. **Quand le RCA se tait, le Bluetooth prend le relais tout seul.**
3. **Connecter un téléphone pour la première fois :** appuyer **3 fois** de suite sur le bouton **WPS**, à l'arrière. Choisir ensuite la Marantz dans la liste Bluetooth du téléphone.
4. **Oublier tous les téléphones :** appuyer 3 fois puis, tout de suite après, **4 fois**.

*(C'est ce qui est prévu. Le programme n'est pas encore écrit.)*

## Bon à savoir sur ce modèle

- **Il ne s'éteint pas complètement.** Avec le bouton ON/STANDBY le son se coupe, mais l'appareil reste connecté au réseau et consomme environ 7 W. Pour une longue absence, le débrancher de la prise.
- **Il peut démarrer avec le volume fort.** Baisser le volume avant de lancer la musique.
- **Il met une à deux minutes à apparaître sur le réseau** après l'allumage.
- **Ne jamais ouvrir l'appareil branché sur la prise.**

## Où les pièces ont été achetées

| Pièce | Magasin |
|---|---|
| Alimentation RECOM RACM65S-24SK/277 | Bürklin (Allemagne), article 33C6388 |
| Écran couleur de 2,25" | Amazon |
| Fils et petits connecteurs (kit JST SH) | Amazon France |
| Résistances, condensateurs et prises à souder | TME (Pologne) |

La liste complète, avec les références, se trouve dans [COMPRAS.fr.md](COMPRAS.fr.md).

## Ce qu'il reste à faire dans ce projet

- [ ] Monter la nouvelle alimentation
- [ ] Faire fabriquer et monter les deux cartes
- [ ] Poser le câble neuf de l'entrée RCA
- [ ] Écrire et tester le programme du Bluetooth et de l'écran
- [ ] Refermer l'appareil et tout tester pendant quelques heures
