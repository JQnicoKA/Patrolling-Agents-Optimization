"""Compare les stratégies de patrouille sur plusieurs cartes, équipes et graines.

Chaque résultat est enregistré dès qu'il est calculé : le benchmark peut être
interrompu (Ctrl+C) puis relancé, il reprend là où il s'était arrêté.

    python benchmark.py                        # benchmark complet
    python benchmark.py --seeds 2 --maps Grid  # version réduite
"""

import argparse
import csv
import os
import time
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

# Un seul cœur, pour ne pas saturer la machine. À définir avant d'importer NumPy.
for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(variable, "1")

from patrol_sim import MAPS, STRATEGIES, Environment, build_policy, simulate  # noqa: E402

RESULTS = Path(__file__).parent / "results"
CSV_PATH = RESULTS / "benchmark.csv"
SUMMARY_PATH = RESULTS / "summary.md"
FIELDS = [
    "map", "agents", "strategy", "mode", "seed",
    "mean_idleness", "max_idleness", "planning_seconds",
]


def load_rows():
    if not CSV_PATH.exists():
        return []
    with CSV_PATH.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def run(maps, agents, seeds):
    """Calcule les simulations manquantes et les ajoute au fichier CSV."""
    done = {(r["map"], int(r["agents"]), r["strategy"], int(r["seed"])) for r in load_rows()}
    todo = [
        key
        for seed in range(seeds)
        for map_name in maps
        for n in agents
        for strategy in STRATEGIES
        if (key := (map_name, n, strategy, seed)) not in done
    ]
    print(f"{len(todo)} simulations à calculer", flush=True)
    environments = {map_name: Environment(map_name) for map_name in maps}

    RESULTS.mkdir(exist_ok=True)
    is_new = not CSV_PATH.exists()
    with CSV_PATH.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, FIELDS, lineterminator="\n")
        if is_new:
            writer.writeheader()
        for count, (map_name, n, strategy, seed) in enumerate(todo, 1):
            env = environments[map_name]
            start = time.perf_counter()
            policy = build_policy(strategy, env, n, seed)
            planning = time.perf_counter() - start
            result = simulate(env, policy)
            writer.writerow({
                "map": map_name,
                "agents": n,
                "strategy": strategy,
                "mode": STRATEGIES[strategy],
                "seed": seed,
                "mean_idleness": round(result.mean_idleness, 4),
                "max_idleness": round(result.max_idleness, 4),
                "planning_seconds": round(planning, 4),
            })
            file.flush()
            if count % 50 == 0 or count == len(todo):
                print(f"{count}/{len(todo)}", flush=True)


def summarize():
    """Écrit les moyennes et écarts-types (entre graines) en Markdown."""
    groups = defaultdict(lambda: defaultdict(list))
    for row in load_rows():
        key = (row["map"], int(row["agents"]))
        for metric in ("mean_idleness", "max_idleness"):
            groups[metric, key][row["strategy"]].append(float(row[metric]))

    lines = [
        "# Résultats du benchmark",
        "",
        "Moyenne ± écart-type entre les graines, en secondes (plus bas = meilleur). "
        "La meilleure moyenne de chaque ligne est en gras.",
    ]
    for metric, title in (
        ("mean_idleness", "Oisiveté moyenne"),
        ("max_idleness", "Oisiveté maximale"),
    ):
        lines += [
            "",
            f"## {title}",
            "",
            "| Carte | Agents | " + " | ".join(STRATEGIES) + " |",
            "| --- | ---: |" + " ---: |" * len(STRATEGIES),
        ]
        for (name, (map_name, n)), by_strategy in groups.items():
            if name != metric:
                continue
            best = min(mean(values) for values in by_strategy.values())
            cells = []
            for strategy in STRATEGIES:
                values = by_strategy.get(strategy)
                if not values:
                    cells.append("–")
                    continue
                spread = stdev(values) if len(values) > 1 else 0
                cell = f"{mean(values):.2f} ± {spread:.2f}"
                cells.append(f"**{cell}**" if mean(values) == best else cell)
            lines.append(f"| {map_name} | {n} | " + " | ".join(cells) + " |")
    SUMMARY_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Résumé écrit dans {SUMMARY_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--maps", nargs="+", choices=list(MAPS), default=list(MAPS))
    parser.add_argument("--agents", nargs="+", type=int, default=[2, 5, 8])
    parser.add_argument("--seeds", type=int, default=10)
    args = parser.parse_args()
    run(args.maps, args.agents, args.seeds)
    summarize()
