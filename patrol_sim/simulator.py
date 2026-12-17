"""Simulation en temps simulé : reproductible et indépendante de la machine."""

import math
from dataclasses import dataclass

import numpy as np

FPS = 30
AGENT_SPEED = 5  # pixels par pas de temps, comme dans la version Pygame


@dataclass
class State:
    """Ce que les stratégies peuvent observer pendant la simulation."""

    time: float
    last_visit: np.ndarray  # instant de la dernière visite de chaque nœud
    positions: list  # position (x, y) de chaque agent
    targets: list  # nœud visé par chaque agent

    def idleness(self, node):
        return self.time - self.last_visit[node]


@dataclass
class SimulationResult:
    """Historique d'une simulation, avec une ligne par pas de temps."""

    times: np.ndarray
    average_idleness: np.ndarray  # moyenne sur les nœuds
    worst_idleness: np.ndarray  # nœud le plus délaissé
    node_idleness: np.ndarray  # (pas, nœuds)
    agent_positions: np.ndarray  # (pas, agents, 2)

    @property
    def mean_idleness(self):
        """Oisiveté moyenne, sur tous les nœuds et toute la durée."""
        return float(self.average_idleness.mean())

    @property
    def max_idleness(self):
        """Pire oisiveté atteinte par un nœud pendant la simulation."""
        return float(self.worst_idleness.max())


def simulate(env, policy, duration=60, speed=AGENT_SPEED):
    """Fait patrouiller les agents pendant `duration` secondes simulées."""
    steps = int(duration * FPS)
    num_agents = len(policy.start_nodes)
    state = State(
        time=0.0,
        last_visit=np.zeros(env.num_nodes),
        positions=[env.positions[node] for node in policy.start_nodes],
        targets=list(policy.start_nodes),
    )
    times = np.arange(1, steps + 1) / FPS
    node_idleness = np.empty((steps, env.num_nodes))
    agent_positions = np.empty((steps, num_agents, 2))

    for step, time in enumerate(times):
        state.time = time
        for agent in range(num_agents):
            x, y = state.positions[agent]
            target = state.targets[agent]
            target_x, target_y = env.positions[target]
            dx, dy = target_x - x, target_y - y
            distance = math.hypot(dx, dy)
            if distance < speed:
                state.last_visit[target] = time
                state.targets[agent] = policy.next_node(agent, target, state)
            else:
                state.positions[agent] = (
                    x + speed * dx / distance,
                    y + speed * dy / distance,
                )
        node_idleness[step] = time - state.last_visit
        agent_positions[step] = state.positions

    return SimulationResult(
        times=times,
        average_idleness=node_idleness.mean(axis=1),
        worst_idleness=node_idleness.max(axis=1),
        node_idleness=node_idleness,
        agent_positions=agent_positions,
    )
