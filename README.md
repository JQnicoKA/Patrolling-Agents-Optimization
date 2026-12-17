# Patrolling Agents Optimization

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Interface-Pygame-2E8B57)
![Licence : GPL v3](https://img.shields.io/badge/Licence-GPLv3-blue.svg)
[![Démo en ligne](https://img.shields.io/badge/Démo-en_ligne-FF4B4B?logo=streamlit&logoColor=white)](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)

**[Essayer la démonstration en ligne](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)** : rien à installer.

[![Cinq agents patrouillent sur la carte Island](docs/simulation.gif)](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)

*Stratégie Cluster + ACO avec cinq agents, en vitesse ×2. Plus un nœud est foncé, plus il attend une visite.*

Simulateur du **problème de patrouille multi-agents** : plusieurs agents se déplacent dans un environnement modélisé par un graphe et doivent visiter chaque nœud aussi régulièrement que possible. Il compare des stratégies en temps réel à des itinéraires calculés à l'avance par colonie de fourmis (ACO), algorithme génétique et clustering K-Means.

Ce projet a été réalisé avec pour scénario la surveillance d'une base militaire.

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
- Simulations de 60 secondes, avec l'oisiveté moyenne et maximale
- **Page web** : patrouille animée, itinéraire de chaque agent, courbes d'oisiveté et comparaison des stratégies
- **Application Pygame** : simulation en temps réel et météo neigeuse, qui ralentit les agents et modifie la carte

## Installation et lancement

Python 3.9 ou une version ultérieure est nécessaire. Toutes les commandes se lancent depuis la racine du dépôt.

```bash
git clone https://github.com/JQnicoKA/Patrolling-Agents-Optimization.git
cd Patrolling-Agents-Optimization
python3 -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
```

### Page web

La page permet de choisir la carte, la stratégie et le nombre d'agents, de voir la patrouille animée et l'itinéraire de chaque agent, et de comparer les stratégies.

```bash
pip install -r webapp/requirements.txt
streamlit run webapp/app.py
```

### Application Pygame

La version d'origine simule la patrouille en temps réel, avec un processus par agent.

```bash
pip install -r requirements.txt
python Patroll/Patrolling.py
```

1. Choisissez **Mono-base** ou **Multi-base**.
2. Réglez la carte, le nombre d'agents et la météo.
3. Cliquez sur une stratégie pour lancer la simulation. Les stratégies ACO calculent d'abord leurs itinéraires, ce qui prend quelques secondes.

## Résultats

Moyennes sur les six cartes et dix graines aléatoires, soit 1 080 simulations de 60 secondes. Les valeurs sont en secondes : plus elles sont basses, meilleur est le résultat.

| Stratégie | Mode | Moyenne, 2 agents | Moyenne, 5 agents | Moyenne, 8 agents | Maximale, 2 agents | Maximale, 5 agents | Maximale, 8 agents |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Random | Mono-base | 12,9 | 7,8 | 6,0 | 54,5 | 51,1 | 46,0 |
| Runtime | Mono-base | 9,2 | 4,6 | 3,0 | 34,0 | 21,0 | 15,9 |
| Multi-ACO | Mono-base | 8,0 | 5,0 | 4,2 | 21,2 | 18,6 | 18,1 |
| Multi-ACO Cluster | Mono-base | 7,7 | 3,8 | 2,9 | 21,5 | 18,5 | 17,4 |
| Génétique + ACO | Multi-base | 8,2 | 4,3 | 3,1 | 28,7 | 20,4 | 17,5 |
| Cluster + ACO | Multi-base | **7,6** | **3,2** | **1,9** | **21,0** | **8,7** | **6,7** |

- **Cluster + ACO (multi-base) est la meilleure stratégie** : elle obtient la plus faible oisiveté moyenne dans 13 des 18 configurations testées (carte et nombre d'agents), et son avance grandit avec la taille de l'équipe.
- **En mono-base, Multi-ACO Cluster et Runtime se partagent la tête** : le premier est devant dans 9 configurations, le second dans 7. Runtime ne demande aucun calcul préalable.
- **Avec deux agents, les stratégies planifiées sont proches** : découper la carte en zones n'apporte presque rien.

Les deux modes ne sont pas strictement comparables : en multi-base, les agents partent de positions choisies par l'algorithme, alors qu'en mono-base ils partent tous du même nœud. De plus, l'oisiveté maximale est plafonnée à 60 secondes, la durée d'une simulation.

Dans le tableau, « Génétique + ACO » et « Cluster + ACO » désignent les versions multi-base de Multi-ACO et de Multi-ACO Cluster. Le [détail par carte](results/summary.md) et les [données brutes](results/benchmark.csv) sont disponibles dans `results/`.

### Reproduire les résultats

Le benchmark utilise un moteur sans affichage, en temps simulé : à graine égale, les résultats sont identiques. Il ne simule pas la neige.

```bash
python benchmark.py                        # ajoute les simulations manquantes
python benchmark.py --seeds 2 --maps Grid  # version réduite
```

Les résultats déjà présents dans `results/benchmark.csv` ne sont pas recalculés. Supprimez ce fichier pour repartir de zéro ; le benchmark complet prend une quinzaine de minutes sur un seul cœur.

## Structure du projet

```text
benchmark.py                  # Comparaison des stratégies
results/                      # Résultats du benchmark
webapp/                       # Page web Streamlit
├── app.py                    # Mise en page et réglages
└── charts.py                 # Animation et graphiques
patrol_sim/                   # Moteur de simulation sans affichage
├── environment.py            # Cartes et graphe pondéré
├── simulator.py              # Déplacements et mesure de l'oisiveté
└── strategies.py             # Stratégies de patrouille
Patroll/                      # Application Pygame et algorithmes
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

Dans l'application Pygame, chaque agent s'exécute dans son propre processus et partage son état grâce au module `multiprocessing` de Python.

## Licence

Projet distribué sous [licence publique générale GNU v3.0](LICENSE).
