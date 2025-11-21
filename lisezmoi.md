---
title: Codi d'après Derrer
subtitle: Feuille de route
---



# Encodage de l'édition

## Démarche

Exemple, pour le livre 8 avec option **-m** qui ajoute le texte depuis les fichiers corr-alto :

```shell
python3 py/integration.py 8 -m
```

❗Attention, la transformation coupe les rubriques qui contiennent un `.` qui ne soit pas final (nombres notamment).

## Correction des sauts de col et de page

Pour mener à bien les corrections, il faut se détacher des fichiers antérieurs.
S'il manque un `/`, on ajoute un ❗ dans le fichier codi.xml

Supprimer les pb et cb de début de livre s'ils sont encodés à la fin du livre précédent.
