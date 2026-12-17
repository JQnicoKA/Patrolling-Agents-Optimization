# Patrolling Agents Optimization

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Interface-Pygame-2E8B57)
![Licence : GPL v3](https://img.shields.io/badge/Licence-GPLv3-blue.svg)
[![Démo en ligne](https://img.shields.io/badge/Démo-en_ligne-FF4B4B?logo=streamlit&logoColor=white)](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)

**[Essayer la démonstration en ligne](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)** : rien à installer.

[![Cinq agents patrouillent sur la carte Island](docs/simulation.gif)](https://patrolling-agents-optimization-gsgb7vgwmpr74up2kxsbat.streamlit.app)

*Stratégie Cluster + ACO avec cinq agents, en vitesse ×2. Plus un nœud est foncé, plus il attend une visite.*

Comment répartir des agents sur une carte pour qu'aucun point ne reste trop longtemps sans visite ? Ce projet compare six stratégies, avec pour scénario la surveillance d'une base militaire.

On mesure l'**oisiveté** d'un point, c'est-à-dire le temps écoulé depuis sa dernière visite. Le but est de réduire l'oisiveté **moyenne** de la carte et l'oisiveté **maximale**, celle du point le plus délaissé.

## Stratégies

| Stratégie | Départ | Fonctionnement |
| --- | --- | --- |
| Random | Commun | Chaque agent rejoint une cible tirée au hasard avec A*. Sert de référence. |
| Runtime | Commun | Chaque agent va vers le voisin le plus délaissé. Parfois, le point le plus délaissé de toute la carte est confié à l'agent le plus proche. |
| Multi-ACO | Commun | Une colonie de fourmis (ACO) construit un itinéraire par agent, pour couvrir ensemble la carte. |
| Multi-ACO Cluster | Commun | K-Means découpe la carte en zones, puis l'ACO calcule un itinéraire dans chacune. Les agents repassent par la base. |
| Génétique + ACO | Séparés | Un algorithme génétique éloigne les points de départ, puis chaque agent fait le tour complet de la carte. |
| Cluster + ACO | Séparés | Même découpage en zones, mais chaque agent démarre et reste dans la sienne. |

## Résultats

Oisiveté en secondes, moyenne de 1 080 simulations sur six cartes (plus bas = meilleur) :

| Stratégie | Moyenne, 2 agents | Moyenne, 5 agents | Moyenne, 8 agents | Maximale, 8 agents |
| --- | ---: | ---: | ---: | ---: |
| Random | 12,9 | 7,8 | 6,0 | 46,0 |
| Runtime | 9,2 | 4,6 | 3,0 | 15,9 |
| Multi-ACO | 8,0 | 5,0 | 4,2 | 18,1 |
| Multi-ACO Cluster | 7,7 | 3,8 | 2,9 | 17,4 |
| Génétique + ACO | 8,2 | 4,3 | 3,1 | 17,5 |
| **Cluster + ACO** | **7,6** | **3,2** | **1,9** | **6,7** |

- **Donner une zone à chaque agent est la meilleure approche** : Cluster + ACO a la plus faible oisiveté moyenne dans 13 configurations sur 18, et son avance grandit avec le nombre d'agents.
- **Une règle simple peut suffire** : Runtime, sans aucun calcul préalable, fait presque jeu égal avec Multi-ACO Cluster à huit agents.

Les stratégies à départs séparés ont un avantage : l'algorithme choisit où placer les agents. Voir le [détail par carte](results/summary.md).

## Pour aller plus loin

<details>
<summary><b>Installation et lancement</b></summary>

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

</details>

<details>
<summary><b>Reproduire les résultats</b></summary>

Le benchmark utilise un moteur sans affichage, en temps simulé : à graine égale, les résultats sont identiques. Il ne simule pas la neige.

```bash
python benchmark.py                        # ajoute les simulations manquantes
python benchmark.py --seeds 2 --maps Grid  # version réduite
```

Les résultats déjà présents dans `results/benchmark.csv` ne sont pas recalculés. Supprimez ce fichier pour repartir de zéro ; le benchmark complet prend une quinzaine de minutes sur un seul cœur.

Le benchmark couvre six cartes, des équipes de 2, 5 et 8 agents et dix graines aléatoires. Chaque simulation dure 60 secondes, ce qui plafonne aussi l'oisiveté maximale. Les [données brutes](results/benchmark.csv) sont dans `results/`.

</details>

<details>
<summary><b>Structure du projet</b></summary>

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

</details>

<details>
<summary><b>Voir la vidéo de présentation du projet</b></summary>

[![Vidéo de présentation du projet](https://img.youtube.com/vi/9rZ2xsm44o8/hqdefault.jpg)](https://www.youtube.com/watch?v=9rZ2xsm44o8)

[Regarder sur YouTube](https://www.youtube.com/watch?v=9rZ2xsm44o8)

</details>

## Licence

Projet distribué sous [licence publique générale GNU v3.0](LICENSE).
