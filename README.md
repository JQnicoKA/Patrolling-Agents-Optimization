# Patrolling Agents Optimization

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/UI-Pygame-2E8B57)
![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)

A simulator for the **multi-agent patrolling problem**: several agents move through an environment modelled as a graph and must visit every node as regularly as possible. It compares real-time strategies with precomputed routes based on ant colony optimization (ACO), a genetic algorithm and K-Means clustering.

This project was developed for the AI50 course, using the surveillance of a military base as its scenario.

## The problem

The *idleness* of a node is the time elapsed since an agent last visited it. The goal is to minimize two criteria:

- **Average idleness**: the mean idleness over all nodes.
- **Worst idleness**: the idleness of the most neglected node.

Agents can start from a single shared base (**mono-base**) or from separate positions (**multi-base**).

## Strategies

| Strategy | Mode | How it works |
| --- | --- | --- |
| Random | Mono-base | Each agent picks a random target and reaches it with A*. Used as a baseline. |
| Runtime | Mono-base | Agents move to the neighbour with the highest idleness. Occasionally, one targets the most neglected node of the whole graph or hands that task to a closer agent. |
| Multi-ACO | Mono-base | ACO builds one route per agent from the shared base, so that together they cover the graph. |
| Multi-ACO | Multi-base | A genetic algorithm spreads out the starting positions, then each agent gets its own tour of the full graph. |
| Multi-ACO Cluster | Both | K-Means splits the graph into connected, balanced zones, then a route is computed inside each zone. |

## Features

- Six maps: Island, MapA, MapB, Grid, Circle and Corridor
- 1 to 10 agents
- Sunny or snowy weather; snow slows the agents down and alters the map
- Live view, with nodes turning from green to red as their idleness grows
- 60-second simulations, ending with a summary and a plot of average idleness

The interface is in French.

## Getting started

### Run from source

Requires Python 3.9 or later.

```bash
git clone https://github.com/JQnicoKA/Patrolling-Agents-Optimization.git
cd Patrolling-Agents-Optimization
pip install pygame numpy networkx scikit-learn matplotlib tqdm
python Patroll/Patrolling.py
```

Run the command from the repository root: the background image is loaded from a relative path.

### Windows executable

A prebuilt executable is stored with [Git LFS](https://git-lfs.com). GitHub's "Download ZIP" may only contain a small pointer file, so clone the repository with Git LFS installed:

```bash
git lfs install
git clone https://github.com/JQnicoKA/Patrolling-Agents-Optimization.git
cd Patrolling-Agents-Optimization
.\Patroll\Patrolling.exe
```

### Usage

1. Choose **Mono-base** or **Multi-base**.
2. Set the map, the number of agents and the weather.
3. Click a strategy to start. ACO strategies first compute their routes, which can take from a few seconds to about half a minute.

Use at least two agents with the multi-base Multi-ACO strategy.

## Results

Average idleness in seconds on the Island map, in mono-base mode (lower is better). Values are approximate, read from the charts in the project slides.

| Agents | Random | Runtime | Multi-ACO | Multi-ACO Cluster |
| ---: | ---: | ---: | ---: | ---: |
| 2 | 15.7 | 10.5 | **8.0** | 8.6 |
| 5 | 9.2 | 4.2 | 5.0 | **4.0** |
| 8 | 8.0 | 3.1 | 4.3 | **2.7** |

On this map, Multi-ACO does best with two agents, while clustering takes the lead as the team grows. Runtime stays close behind with larger teams and needs no precomputation.

The [project slides](Projet-de-Patrolling%20-%20Sujet.odp) contain the full comparison across all six maps, including worst idleness and multi-base results.

## Project structure

```text
Patroll/
├── Patrolling.py              # Entry point and simulation loop
├── display.py                 # Menus, rendering, metrics and weather
├── config.py                  # Map definitions, agent speed and frame rate
└── algos/
    ├── algorandom.py          # Random strategy
    ├── algoruntime.py         # Runtime strategy
    ├── algoaco.py             # Ant colony optimization
    ├── genetic.py             # Genetic placement of starting positions
    ├── algoacoclustering.py   # K-Means clustering combined with ACO
    └── algochemin.py          # Agents following precomputed routes
```

Each agent runs in its own process and shares its state through Python's `multiprocessing` module.

## License

Distributed under the [GNU General Public License v3.0](LICENSE).
