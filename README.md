# Patrolling Agents Optimization

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Interface-Pygame-2E8B57)
![Licence : GPL v3](https://img.shields.io/badge/Licence-GPLv3-blue.svg)

Simulateur du **problème de patrouille multi-agents** : plusieurs agents se déplacent dans un environnement modélisé par un graphe et doivent visiter chaque nœud aussi régulièrement que possible. Il compare des stratégies en temps réel à des itinéraires calculés à l'avance par colonie de fourmis (ACO), algorithme génétique et clustering K-Means.

Ce projet a été réalisé dans le cadre du cours AI50, avec pour scénario la surveillance d'une base militaire.

## Le problème

L'*oisiveté* d'un nœud est le temps écoulé depuis la dernière visite d'un agent. L'objectif est de minimiser deux critères :

- **Oisiveté moyenne** : la moyenne des oisivetés de tous les nœuds.
- **Oisiveté maximale** : l'oisiveté du nœud le plus délaissé.

Les agents peuvent partir d'une base commune (**mono-base**) ou de positions distinctes (**multi-base**).

## Stratégies

| Stratégie | Mode | Fonctionnement |
| --- | --- | --- |
| Random | Mono-base | Chaque agent choisit une cible au hasard et la rejoint avec A*. Sert de référence. |
| Runtime | Mono-base | Les agents vont vers le voisin dont l'oisiveté est la plus élevée. De temps en temps, l'un d'eux vise le nœud le plus délaissé de tout le graphe ou confie cette tâche à un agent plus proche. |
| Multi-ACO | Mono-base | L'ACO construit un itinéraire par agent depuis la base commune, de sorte que l'ensemble couvre le graphe. |
| Multi-ACO | Multi-base | Un algorithme génétique répartit les positions de départ, puis chaque agent reçoit sa propre tournée du graphe complet. |
| Multi-ACO Cluster | Les deux | K-Means découpe le graphe en zones connexes et équilibrées, puis un itinéraire est calculé dans chaque zone. |

## Fonctionnalités

- Six cartes : Island, MapA, MapB, Grid, Circle et Corridor
- De 1 à 10 agents
- Météo ensoleillée ou neigeuse ; la neige ralentit les agents et modifie la carte
- Affichage en direct, où les nœuds passent du vert au rouge à mesure que leur oisiveté augmente
- Simulations de 60 secondes, suivies d'un bilan et d'un graphique de l'oisiveté moyenne

## Installation et lancement

### Depuis les sources

Python 3.9 ou une version ultérieure est nécessaire.

```bash
git clone https://github.com/JQnicoKA/Patrolling-Agents-Optimization.git
cd Patrolling-Agents-Optimization
pip install pygame numpy networkx scikit-learn matplotlib tqdm
python Patroll/Patrolling.py
```

Lancez la commande depuis la racine du dépôt : l'image de fond est chargée à partir d'un chemin relatif.

### Exécutable Windows

Un exécutable est stocké avec [Git LFS](https://git-lfs.com). L'option « Download ZIP » de GitHub peut ne fournir qu'un petit fichier pointeur : clonez plutôt le dépôt avec Git LFS installé.

```bash
git lfs install
git clone https://github.com/JQnicoKA/Patrolling-Agents-Optimization.git
cd Patrolling-Agents-Optimization
.\Patroll\Patrolling.exe
```

### Utilisation

1. Choisissez **Mono-base** ou **Multi-base**.
2. Réglez la carte, le nombre d'agents et la météo.
3. Cliquez sur une stratégie pour lancer la simulation. Les stratégies ACO calculent d'abord leurs itinéraires, ce qui peut prendre de quelques secondes à environ une demi-minute.

Utilisez au moins deux agents avec la stratégie Multi-ACO en multi-base.

## Résultats

Oisiveté moyenne en secondes sur la carte Island, en mono-base (plus la valeur est basse, meilleur est le résultat). Les valeurs sont approximatives, car lues sur les graphiques de la présentation.

| Agents | Random | Runtime | Multi-ACO | Multi-ACO Cluster |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 15,7 | 10,5 | **8,0** | 8,6 |
| 5 | 9,2 | 4,2 | 5,0 | **4,0** |
| 8 | 8,0 | 3,1 | 4,3 | **2,7** |

Sur cette carte, Multi-ACO donne le meilleur résultat avec deux agents, puis le clustering prend l'avantage quand l'équipe s'agrandit. Runtime reste proche avec des équipes plus nombreuses et ne demande aucun calcul préalable.

La [présentation du projet](Projet-de-Patrolling%20-%20Sujet.odp) (en anglais) contient la comparaison complète sur les six cartes, avec l'oisiveté maximale et les résultats en multi-base.

## Structure du projet

```text
Patroll/
├── Patrolling.py              # Point d'entrée et boucle de simulation
├── display.py                 # Menus, affichage, métriques et météo
├── config.py                  # Cartes, vitesse des agents et fréquence d'affichage
└── algos/
    ├── algorandom.py          # Stratégie Random
    ├── algoruntime.py         # Stratégie Runtime
    ├── algoaco.py             # Optimisation par colonie de fourmis
    ├── genetic.py             # Placement génétique des positions de départ
    ├── algoacoclustering.py   # Clustering K-Means combiné à l'ACO
    └── algochemin.py          # Agents suivant un itinéraire précalculé
```

Chaque agent s'exécute dans son propre processus et partage son état grâce au module `multiprocessing` de Python.

## Licence

Projet distribué sous [licence publique générale GNU v3.0](LICENSE).
