"""Cartes et graphe pondéré sur lesquels patrouillent les agents."""

import sys
from functools import cached_property
from pathlib import Path

import networkx as nx

# Les cartes et les algorithmes d'origine sont partagés avec la version Pygame.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Patroll"))

from algos.algoaco import build_weighted_graph  # noqa: E402
from config import maps as MAPS  # noqa: E402

# Dimensions de la fenêtre Pygame : elles fixent l'échelle des distances.
WIDTH, HEIGHT = 750, 520


def scale_positions(nodes):
    """Met la carte à l'échelle de la fenêtre, comme dans la version Pygame."""
    xs, ys = zip(*nodes)
    width, height = max(xs) - min(xs), max(ys) - min(ys)
    scale = min(WIDTH / width, HEIGHT / height) * 0.9
    offset_x = (WIDTH - width * scale) / 2
    offset_y = (HEIGHT - height * scale) / 2
    return [
        ((x - min(xs)) * scale + offset_x, (y - min(ys)) * scale + offset_y)
        for x, y in nodes
    ]


class Environment:
    """Une carte : positions des nœuds, arêtes et graphe pondéré par la distance."""

    def __init__(self, map_name):
        self.name = map_name
        self.positions = scale_positions(MAPS[map_name]["nodes"])
        self.edges = MAPS[map_name]["edges"]
        self.graph = build_weighted_graph(self.positions, self.edges)
        self.neighbors = {node: sorted(self.graph[node]) for node in self.graph}

    @property
    def num_nodes(self):
        return len(self.positions)

    @cached_property
    def shortest_paths(self):
        """Plus courts chemins (en distance) entre toutes les paires de nœuds."""
        return dict(nx.all_pairs_dijkstra_path(self.graph, weight="weight"))
