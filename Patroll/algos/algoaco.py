from tqdm import tqdm
import numpy as np
import networkx as nx
from algos.genetic import aco_parameters_with_genetic, compute_weighted_distance_matrix


# ALGORITHME ACO
def initialize_pheromones(num_nodes, tau_0=1.0):
    """Initialise la matrice de phéromones."""
    return np.full((num_nodes, num_nodes), tau_0)

def calculate_visibility(distance_matrix):
    """Calcule la matrice de visibilité (1 / distance)."""
    with np.errstate(divide='ignore'):
        visibility = 1 / distance_matrix
        visibility[distance_matrix == 0] = 0
    return visibility

def select_next_nodes(current_nodes, unvisited, attractiveness, adjacency):
    """Tire au sort le prochain noeud de chaque fourmi (une ligne par fourmi)."""
    # Voisins directs non visités ou, à défaut, n'importe quel noeud non visité
    allowed = unvisited & adjacency[current_nodes]
    blocked = ~allowed.any(axis=1)
    allowed[blocked] = unvisited[blocked]

    # Tirage proportionnel à l'attractivité, par somme cumulée
    cumulative = np.cumsum(attractiveness[current_nodes] * allowed, axis=1)
    thresholds = np.random.random(len(current_nodes)) * cumulative[:, -1]
    return np.argmax(cumulative > thresholds[:, None], axis=1)

def construct_solutions(num_ants, num_agents, start_node, attractiveness, adjacency):
    """
    Construit les solutions de toutes les fourmis en parallèle.

    Les agents choisissent un noeud à tour de rôle jusqu'à ce que tous soient visités,
    puis reviennent au départ. Renvoie les noeuds d'origine et d'arrivée de chaque
    déplacement (une ligne par fourmi) : le déplacement k revient à l'agent k % num_agents.
    """
    num_nodes = len(adjacency)
    ants = np.arange(num_ants)
    unvisited = np.ones((num_ants, num_nodes), dtype=bool)
    unvisited[:, start_node] = False
    current = np.full((num_ants, num_agents), start_node)
    origins = np.empty((num_ants, num_nodes - 1 + num_agents), dtype=int)
    destinations = np.full_like(origins, start_node)

    for step in range(num_nodes - 1):
        agent = step % num_agents
        next_nodes = select_next_nodes(current[:, agent], unvisited, attractiveness, adjacency)
        origins[:, step] = current[:, agent]
        destinations[:, step] = next_nodes
        unvisited[ants, next_nodes] = False
        current[:, agent] = next_nodes
    # Retour au noeud de départ, dans la continuité du tour de rôle
    for step in range(num_nodes - 1, num_nodes - 1 + num_agents):
        origins[:, step] = current[:, step % num_agents]
    return origins, destinations

def update_pheromones(pheromones, origins, destinations, lengths, rho, Q):
    """Évapore les phéromones, puis chaque fourmi en dépose sur ses déplacements."""
    pheromones *= (1 - rho)
    np.add.at(pheromones, (origins, destinations), (Q / lengths)[:, None])
    return pheromones

def aco_tsp(distance_matrix, start_node, graph, num_agents, num_ants=100, num_iterations=100, alpha=1.0, beta=2.0, rho=0.5, Q=100):
    """Algorithme principal ACO pour le TSP."""
    num_nodes = distance_matrix.shape[0]
    if num_nodes == 1:
        return [[start_node, start_node] for _ in range(num_agents)], 0.0

    pheromones = initialize_pheromones(num_nodes)
    visibility = calculate_visibility(distance_matrix) ** beta
    adjacency = nx.to_numpy_array(graph, nodelist=range(num_nodes), weight=None) > 0
    best_moves = None
    best_length = float('inf')

    for _ in tqdm(range(num_iterations), desc="Optimizing"):
        attractiveness = pheromones ** alpha * visibility
        origins, destinations = construct_solutions(num_ants, num_agents, start_node, attractiveness, adjacency)
        lengths = distance_matrix[origins, destinations].sum(axis=1)

        best_ant = np.argmin(lengths)
        if lengths[best_ant] < best_length:
            best_moves, best_length = destinations[best_ant], float(lengths[best_ant])

        pheromones = update_pheromones(pheromones, origins, destinations, lengths, rho, Q)

    best_solution = [[start_node] + best_moves[agent::num_agents].tolist() for agent in range(num_agents)]
    return best_solution, best_length


start_node = 0

# CORRECTION CHEMIN
def validate_path(graph, path):
    for i in range(len(path) - 1):
        if not graph.has_edge(path[i], path[i + 1]):
            return False
    return True


def correct_path(graph, path):
    corrected_path = []
    for i in range(len(path) - 1):
        if graph.has_edge(path[i], path[i + 1]):
            corrected_path.append(path[i])
        else:
            # Trouver le chemin le plus court entre path[i] et path[i + 1]
            shortest_subpath = nx.shortest_path(graph, source=path[i], target=path[i + 1])
            corrected_path.extend(shortest_subpath[:-1])  # Ajouter le chemin sans dupliquer le nœud cible
    corrected_path.append(path[-1])  # Ajouter le dernier nœud
    return corrected_path

# Renvoie les chemin de l'algo génétique
def generate_path_with_genetic(nodes_position, edges, num_agents):
    all_path = []
    nodes, graph, distance_matrix = aco_parameters_with_genetic(nodes_position, edges, num_agents)
    for node in nodes :
        path, best_lenth=aco_tsp(distance_matrix, node, graph, 1)
        path = path[0]
        is_valid = validate_path(graph, path)
        if not is_valid:
            path = correct_path(graph, path)
        all_path.append(path)
        print(f"path: {path}")
    return all_path

# Fonction : Calculer les poids des arêtes
def calculate_edge_weights(nodes_position, edges):
    weighted_edges = []
    for u, v in edges:
        x_u, y_u = nodes_position[u]
        x_v, y_v = nodes_position[v]
        weight = np.sqrt((x_u - x_v) ** 2 + (y_u - y_v) ** 2)
        weighted_edges.append((u, v, weight))
    return weighted_edges


# Construire un graphe pondéré
def build_weighted_graph(nodes_position, edges):
    weighted_edges = calculate_edge_weights(nodes_position, edges)
    graph = nx.Graph()
    graph.add_nodes_from(range(len(nodes_position)))
    for u, v, weight in weighted_edges:
        graph.add_edge(u, v, weight=weight)
    return graph

# Renvoie le chemin de l'ACO commencant au noeud 0
def generate_path(num_agents,nodes_position, edges):
    graph = build_weighted_graph(nodes_position, edges)
    distance_matrix = compute_weighted_distance_matrix(graph)
    
    path, best_lenth=aco_tsp(distance_matrix, 0, graph,num_agents)
    for i in range(len(path)):
        is_valid = validate_path(graph, path[i])
        if not is_valid:
            path[i] = correct_path(graph, path[i])
    print(f"Chemin trouvé : {path}")

    return path


