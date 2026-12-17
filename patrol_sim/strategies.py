"""Stratégies de patrouille.

Une stratégie fournit les nœuds de départ (`start_nodes`) et choisit le prochain
nœud d'un agent à chaque arrivée (`next_node`).
"""

import contextlib
import math
import os
import random

import numpy as np
from threadpoolctl import threadpool_limits

from .environment import Environment  # noqa: F401  (rend `algos` importable)

from algos.algoaco import generate_path, generate_path_with_genetic
from algos.algoacoclustering import (
    generate_path_cluster_monobase,
    generate_path_cluster_multibase,
)


class RoutePolicy:
    """Chaque agent parcourt en boucle un itinéraire calculé à l'avance."""

    def __init__(self, routes):
        self.routes = [[int(node) for node in route] for route in routes]
        self.start_nodes = [route[0] for route in self.routes]
        self._index = [0] * len(self.routes)

    def next_node(self, agent, node, state):
        route = self.routes[agent]
        self._index[agent] = (self._index[agent] + 1) % len(route)
        return route[self._index[agent]]


class RandomPolicy:
    """Chaque agent rejoint une cible au hasard par le plus court chemin."""

    def __init__(self, env, num_agents, rng):
        self.env = env
        self.rng = rng
        self.start_nodes = [0] * num_agents
        self._paths = [[] for _ in range(num_agents)]

    def next_node(self, agent, node, state):
        while not self._paths[agent]:
            goal = self.rng.randrange(self.env.num_nodes)
            self._paths[agent] = self.env.shortest_paths[node][goal][1:]
        return self._paths[agent].pop(0)


class RuntimePolicy:
    """Choix local du voisin le plus délaissé, avec des décisions globales.

    De temps en temps, un agent repère le nœud le plus délaissé du graphe et
    confie sa visite à l'agent le plus proche, éventuellement lui-même.
    """

    GLOBAL_PROBABILITY = 0.1
    IDLENESS_THRESHOLD = 10  # secondes

    def __init__(self, env, num_agents, rng):
        self.env = env
        self.rng = rng
        self.start_nodes = [0] * num_agents
        self._paths = [[] for _ in range(num_agents)]
        self._claimed = set()  # nœuds déjà confiés à un agent

    def next_node(self, agent, node, state):
        self._claimed.discard(node)
        if (
            len(self._paths) > 1
            and not self._paths[agent]
            and self.rng.random() < self.GLOBAL_PROBABILITY
        ):
            self._assign_most_idle_node(agent, node, state)
        if self._paths[agent]:
            return self._paths[agent].pop(0)
        return self._most_idle_neighbor(agent, node, state)

    def _assign_most_idle_node(self, agent, node, state):
        free_nodes = [n for n in range(self.env.num_nodes) if n not in self._claimed]
        goal = max(free_nodes, key=state.idleness)
        if state.idleness(goal) <= self.IDLENESS_THRESHOLD:
            return
        closest = min(
            range(len(self._paths)),
            key=lambda a: math.dist(state.positions[a], self.env.positions[goal]),
        )
        if self._paths[closest]:
            return  # l'agent le plus proche a déjà une mission
        # Un autre agent rejoint d'abord le nœud vers lequel il se dirige.
        origin = node if closest == agent else state.targets[closest]
        self._paths[closest] = self.env.shortest_paths[origin][goal][1:]
        self._claimed.add(goal)

    def _most_idle_neighbor(self, agent, node, state):
        neighbors = self.env.neighbors[node]
        targeted = {t for a, t in enumerate(state.targets) if a != agent}
        candidates = [n for n in neighbors if n not in targeted] or list(neighbors)
        self.rng.shuffle(candidates)  # départage les égalités au hasard
        return max(candidates, key=state.idleness)


# Nom -> (mode, calcul des itinéraires) pour les stratégies planifiées.
_PLANNERS = {
    "Multi-ACO": (
        "mono-base",
        lambda env, n: generate_path(n, env.positions, env.edges),
    ),
    "Multi-ACO Cluster": (
        "mono-base",
        lambda env, n: generate_path_cluster_monobase(n, env.positions, env.edges),
    ),
    "Génétique + ACO": (
        "multi-base",
        lambda env, n: generate_path_with_genetic(env.positions, env.edges, n),
    ),
    "Cluster + ACO": (
        "multi-base",
        lambda env, n: generate_path_cluster_multibase(n, env.positions, env.edges),
    ),
}

# Nom -> mode, dans l'ordre d'affichage.
STRATEGIES = {
    "Random": "mono-base",
    "Runtime": "mono-base",
    **{name: mode for name, (mode, _) in _PLANNERS.items()},
}


def build_policy(strategy, env, num_agents, seed=0):
    """Prépare une stratégie. À graine égale, le résultat est identique."""
    if strategy == "Random":
        return RandomPolicy(env, num_agents, random.Random(seed))
    if strategy == "Runtime":
        return RuntimePolicy(env, num_agents, random.Random(seed))

    _, plan = _PLANNERS[strategy]
    # Les algorithmes d'origine utilisent les générateurs aléatoires globaux
    # et affichent leur progression dans le terminal.
    random.seed(seed)
    np.random.seed(seed)
    # Sur de si petites cartes, répartir K-Means sur plusieurs cœurs le ralentit.
    with open(os.devnull, "w") as null, threadpool_limits(1):
        with contextlib.redirect_stdout(null), contextlib.redirect_stderr(null):
            return RoutePolicy(plan(env, num_agents))
