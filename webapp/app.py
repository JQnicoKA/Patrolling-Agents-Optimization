"""Page web de démonstration.

Lancement, depuis la racine du dépôt : streamlit run webapp/app.py
"""

import sys
import threading
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import charts  # noqa: E402
from patrol_sim import MAPS, STRATEGIES, Environment, build_policy, simulate  # noqa: E402

REPOSITORY = "https://github.com/JQnicoKA/Patrolling-Agents-Optimization"
DESCRIPTIONS = {
    "Random": "Chaque agent rejoint une cible tirée au hasard. Sert de référence.",
    "Runtime": "Chaque agent va vers le voisin le plus délaissé et vise parfois "
               "le nœud le plus délaissé de toute la carte. Aucun calcul préalable.",
    "Multi-ACO": "Une colonie de fourmis construit un itinéraire par agent, "
                 "tous partant du même nœud.",
    "Multi-ACO Cluster": "K-Means découpe la carte en zones. Chaque agent patrouille "
                         "la sienne et repasse régulièrement par la base commune.",
    "Génétique + ACO": "Un algorithme génétique éloigne les points de départ, puis "
                       "chaque agent fait le tour complet de la carte.",
    "Cluster + ACO": "K-Means découpe la carte en zones. Chaque agent démarre et "
                     "reste dans la sienne.",
}


@st.cache_resource
def planning_lock():
    # Les algorithmes utilisent les générateurs aléatoires globaux : deux
    # visiteurs ne doivent pas calculer leurs itinéraires en même temps.
    return threading.Lock()


@st.cache_data(max_entries=30, show_spinner="Calcul des itinéraires et simulation…")
def run_simulation(map_name, strategy, num_agents, seed):
    env = Environment(map_name)
    with planning_lock():
        start = time.perf_counter()
        policy = build_policy(strategy, env, num_agents, seed)
        planning = time.perf_counter() - start
    return simulate(env, policy), getattr(policy, "routes", None), planning


@st.cache_data
def load_benchmark():
    return pd.read_csv(ROOT / "results" / "benchmark.csv")


def seconds(value):
    return f"{value:.1f} s".replace(".", ",")


st.set_page_config(page_title="Patrouille multi-agents", page_icon="🛰️", layout="wide")
theme = charts.THEMES["dark" if st.context.theme.type == "dark" else "light"]

st.title("Patrouille multi-agents")
st.markdown(
    "Comment répartir des agents sur une carte pour qu'aucun point ne reste trop "
    "longtemps sans visite ? Cette page compare six stratégies. On mesure "
    "l'**oisiveté** : le temps écoulé depuis la dernière visite d'un nœud. "
    f"[Code source]({REPOSITORY})"
)

map_column, strategy_column, agents_column, seed_column = st.columns([2, 3, 3, 2])
map_name = map_column.selectbox("Carte", list(MAPS))
strategy = strategy_column.selectbox(
    "Stratégie", list(STRATEGIES), index=list(STRATEGIES).index("Cluster + ACO"),
    format_func=lambda name: f"{name} ({STRATEGIES[name]})",
)
num_agents = agents_column.slider("Nombre d'agents", 1, 10, 5)
seed = seed_column.number_input(
    "Graine aléatoire", 0, 9999, 0,
    help="La même graine redonne exactement la même simulation.",
)
st.caption(DESCRIPTIONS[strategy])

env = Environment(map_name)
result, routes, planning = run_simulation(map_name, strategy, num_agents, seed)

columns = st.columns(3)
columns[0].metric("Oisiveté moyenne", seconds(result.mean_idleness))
columns[1].metric(
    "Oisiveté maximale", seconds(result.max_idleness),
    help="Plus longue attente d'un nœud pendant les 60 secondes simulées.",
)
columns[2].metric("Calcul des itinéraires", seconds(planning))

simulation_tab, routes_tab, comparison_tab = st.tabs(
    ["Simulation", "Itinéraires", "Comparaison"]
)

with simulation_tab:
    st.plotly_chart(
        charts.patrol_animation(env, result, theme), theme=None, key="patrol",
        config={"displayModeBar": False},
    )
    st.caption(
        "Lecture à vitesse ×2. Les agents sont en orange ; la couleur d'un nœud "
        "indique depuis combien de temps il attend une visite."
    )
    st.subheader("Évolution de l'oisiveté")
    st.plotly_chart(
        charts.idleness_curves(result, theme), theme=None, key="curves",
        config={"displayModeBar": False},
    )
    with st.expander("Voir les données"):
        st.dataframe(
            pd.DataFrame({
                "Temps (s)": result.times[29::30].round(),
                "Moyenne (s)": result.average_idleness[29::30].round(2),
                "Maximale (s)": result.worst_idleness[29::30].round(2),
            }),
            hide_index=True,
        )

with routes_tab:
    if routes is None:
        st.info(
            f"{strategy} ne prépare pas d'itinéraire : les agents décident à chaque nœud."
        )
    else:
        st.caption("Itinéraire de chaque agent en bleu, point de départ en orange.")
        st.plotly_chart(
            charts.route_maps(env, routes, theme), theme=None, key="routes",
            config={"displayModeBar": False},
        )

with comparison_tab:
    benchmark = load_benchmark()
    sizes = sorted(benchmark["agents"].unique())
    size = min(sizes, key=lambda n: abs(n - num_agents))
    rows = benchmark[(benchmark["map"] == map_name) & (benchmark["agents"] == size)]
    note = (
        f" Le benchmark couvre {', '.join(map(str, sizes))} agents : "
        "la taille la plus proche est affichée." if size != num_agents else ""
    )
    st.caption(
        f"Carte {map_name}, {size} agents, moyenne sur {rows['seed'].nunique()} graines.{note}"
    )
    tables = {}
    for column, metric, title in zip(
        st.columns(2), ("mean_idleness", "max_idleness"),
        ("Oisiveté moyenne", "Oisiveté maximale"),
    ):
        summary = rows.groupby("strategy")[metric].agg(["mean", "std"]).reset_index()
        tables[title] = summary.set_index("strategy")["mean"].round(2)
        column.subheader(title)
        column.plotly_chart(
            charts.benchmark_bars(summary, strategy, theme), theme=None, key=metric,
            config={"displayModeBar": False},
        )
    with st.expander("Voir les données"):
        table = pd.DataFrame(tables).loc[list(STRATEGIES)].rename_axis("Stratégie")
        table.insert(0, "Mode", pd.Series(STRATEGIES))
        st.dataframe(table)
    st.caption(
        "En multi-base, l'algorithme choisit les points de départ ; en mono-base, tous "
        "les agents partent du même nœud. Les deux modes ne sont donc pas strictement "
        "comparables."
    )
