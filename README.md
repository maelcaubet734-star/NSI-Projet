# Labyrinthe 2D — Projet Pygame

Jeu d'exploration de labyrinthe en 2D développé en Python avec **Pygame**. Le joueur incarne une boule qui doit traverser un grand labyrinthe jusqu'à la sortie.

## Fonctionnalités
- Génération aléatoire d'un grand labyrinthe avec passages ouverts pour fluidifier l'exploration.
- Déplacement fluide de la boule avec gestion des collisions contre les murs et course au sprint.
- Caméra centrée sur le joueur, effet d'éclairage progressif et mini-carte en temps réel.
- Détection de la sortie avec écran de victoire et régénération rapide d'une nouvelle partie.
- Page de présentation HTML associée au projet.

## Installation et lancement

1. Installer **Pygame** si nécessaire :
   ```bash
   pip install pygame
   Lancer le jeu depuis le dossier du projet : python 2D lab.py
   
### Contrôles

Déplacer la boule : Flèches directionnelles ou touches Z / Q / S / D

Courir : Shift (gauche ou droite)

Nouveau labyrinthe : R

Quitter : Échap ou fermeture de la fenêtre

### Organisation de l'équipe et répartition des tâches

L'équipe travaille de manière transversale afin d'éviter une séparation rigide entre le code, l'interface web et les éléments visuels :

### Développement & gameplay : génération du labyrinthe, déplacements, collisions, caméra, mini-carte, condition de sortie et suivi du dépôt.

Visuels, intégration & site web (dont Axel) : création des éléments visuels/textures, participation à leur intégration et leurs tests dans le programme Python, ainsi que mise à jour de la page HTML.

### Suivi et progression

Historique Git : commits réguliers structurés (ex. feat(...) : ..., fix(...) : ..., docs(...) : ...) pour suivre l'évolution du projet.

Communication : points d'avancement réguliers avec le chef de projet.

État actuel : labyrinthe jouable avec boule, caméra, éclairage, mini-carte, sortie et page HTML clarifiant les rôles ; poursuite des améliorations et tests jusqu'à la finalisation.
