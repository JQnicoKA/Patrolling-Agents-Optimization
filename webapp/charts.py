"""Graphiques Plotly de la page web."""

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

FPS = 30
FRAME_STEP = 3  # une image toutes les 0,1 s simulée
PLAYBACK_MS = 50  # affichée 50 ms : lecture à vitesse x2
IDLENESS_CAP = 20  # secondes : au-delà, la couleur ne change plus
FONT = "system-ui, -apple-system, 'Segoe UI', sans-serif"

_BLUES = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

THEMES = {
    "light": {
        "surface": "#ffffff", "ink": "#191919", "muted": "#666666",
        "grid": "#e7e7e7", "axis": "#c2c2c2",
        "blue": "#257de0", "orange": "#f47230", "ramp": _BLUES,
    },
    "dark": {
        "surface": "#0e1117", "ink": "#efefef", "muted": "#9c9c9c",
        "grid": "#303030", "axis": "#474747",
        "blue": "#338ced", "orange": "#e76624", "ramp": _BLUES[::-1],
    },
}


def _layout(theme, height, **extra):
    return {
        "height": height,
        "margin": {"l": 10, "r": 10, "t": 30, "b": 10},
        "paper_bgcolor": theme["surface"],
        "plot_bgcolor": theme["surface"],
        "font": {"family": FONT, "color": theme["muted"], "size": 13},
        "separators": ", ",
        **extra,
    }


def _edge_lines(env):
    """Toutes les arêtes en une seule trace, séparées par des coupures."""
    xs, ys = [], []
    for a, b in env.edges:
        xs += [env.positions[a][0], env.positions[b][0], None]
        ys += [env.positions[a][1], env.positions[b][1], None]
    return xs, ys


def patrol_animation(env, result, theme):
    node_x, node_y = zip(*env.positions)
    edge_x, edge_y = _edge_lines(env)
    num_agents = result.agent_positions.shape[1]

    def node_style(step):
        idleness = result.node_idleness[step].round(1)
        return {"marker": {"color": idleness}, "customdata": idleness}

    steps = list(range(0, len(result.times), FRAME_STEP))
    if steps[-1] != len(result.times) - 1:
        steps.append(len(result.times) - 1)

    figure = go.Figure(
        data=[
            go.Scatter(
                x=edge_x, y=edge_y, mode="lines", hoverinfo="skip",
                line={"color": theme["axis"], "width": 2},
            ),
            go.Scatter(
                x=node_x, y=node_y, mode="markers",
                customdata=result.node_idleness[0].round(1),
                text=[str(node) for node in range(env.num_nodes)],
                hovertemplate="Nœud %{text}<br>Oisiveté : %{customdata:.1f} s<extra></extra>",
                marker={
                    "size": 18, "color": result.node_idleness[0].round(1),
                    "cmin": 0, "cmax": IDLENESS_CAP,
                    "colorscale": theme["ramp"], "showscale": True,
                    "line": {"width": 2, "color": theme["surface"]},
                    "colorbar": {
                        "title": {"text": "Oisiveté (s)"}, "thickness": 12,
                        "tickvals": [0, 5, 10, 15, 20],
                        "ticktext": ["0", "5", "10", "15", "20 et +"],
                        "outlinewidth": 0,
                    },
                },
            ),
            go.Scatter(
                x=result.agent_positions[0, :, 0], y=result.agent_positions[0, :, 1],
                mode="markers+text", text=[str(a + 1) for a in range(num_agents)],
                textfont={"color": "#ffffff", "size": 12, "weight": 700},
                hovertemplate="Agent %{text}<extra></extra>",
                marker={
                    "size": 22, "color": theme["orange"],
                    "line": {"width": 2, "color": theme["surface"]},
                },
            ),
        ],
        frames=[
            go.Frame(
                name=str(step),
                traces=[1, 2],
                data=[
                    go.Scatter(**node_style(step)),
                    go.Scatter(
                        x=result.agent_positions[step, :, 0].round(1),
                        y=result.agent_positions[step, :, 1].round(1),
                    ),
                ],
            )
            for step in steps
        ],
    )

    play = {
        "frame": {"duration": PLAYBACK_MS, "redraw": False},
        "transition": {"duration": 0}, "fromcurrent": True, "mode": "immediate",
    }
    jump = {
        "frame": {"duration": 0, "redraw": False},
        "transition": {"duration": 0}, "mode": "immediate",
    }
    marks = [s for s in steps if s % FPS == 0] + [steps[-1]]
    figure.update_layout(
        _layout(theme, 600),
        showlegend=False,
        xaxis={"visible": False, "fixedrange": True},
        yaxis={
            "visible": False, "fixedrange": True, "autorange": "reversed",
            "scaleanchor": "x",
        },
        updatemenus=[{
            "type": "buttons", "direction": "left", "showactive": False,
            "x": 0, "y": -0.04, "xanchor": "left", "yanchor": "top",
            "bgcolor": theme["surface"], "bordercolor": theme["axis"],
            "font": {"color": theme["ink"]},
            "buttons": [
                {"label": "▶ Lecture", "method": "animate", "args": [None, play]},
                {"label": "Pause", "method": "animate", "args": [[None], jump]},
            ],
        }],
        sliders=[{
            "x": 0.24, "len": 0.76, "y": -0.02, "yanchor": "top",
            "currentvalue": {"prefix": "Temps : ", "suffix": " s", "font": {"color": theme["ink"]}},
            "bgcolor": theme["grid"], "bordercolor": theme["axis"],
            "ticklen": 0, "minorticklen": 0, "font": {"color": "rgba(0,0,0,0)"},
            "steps": [
                {
                    "label": str(round(result.times[s])), "method": "animate",
                    "args": [[str(s)], jump],
                }
                for s in marks
            ],
        }],
    )
    return figure


def idleness_curves(result, theme):
    step = 6  # un point toutes les 0,2 s
    figure = go.Figure()
    for name, values, color in (
        ("Nœud le plus délaissé", result.worst_idleness, theme["orange"]),
        ("Moyenne des nœuds", result.average_idleness, theme["blue"]),
    ):
        figure.add_scatter(
            x=result.times[::step].round(1), y=values[::step].round(2), name=name,
            mode="lines", line={"color": color, "width": 2},
            hovertemplate="%{y:.1f} s",
        )
    figure.update_layout(
        _layout(theme, 340),
        hovermode="x unified",
        legend={"orientation": "h", "x": 0, "y": 1.02, "yanchor": "bottom"},
        xaxis={
            "title": {"text": "Temps simulé (s)"}, "automargin": True, "range": [0, result.times[-1]],
            "showgrid": False, "linecolor": theme["axis"],
        },
        yaxis={
            "title": {"text": "Oisiveté (s)"}, "automargin": True, "rangemode": "tozero",
            "gridcolor": theme["grid"], "zerolinecolor": theme["axis"],
        },
    )
    return figure


def route_maps(env, routes, theme):
    """Une petite carte par agent : son itinéraire en bleu, le reste en gris."""
    columns = min(len(routes), 3)
    rows = -(-len(routes) // columns)
    titles = [
        f"Agent {a + 1} : {len(set(route))} nœuds" for a, route in enumerate(routes)
    ]
    figure = make_subplots(
        rows=rows, cols=columns, subplot_titles=titles,
        horizontal_spacing=0.03, vertical_spacing=0.28 / rows if rows > 1 else 0,
    )
    edge_x, edge_y = _edge_lines(env)
    for index, route in enumerate(routes):
        cell = {"row": index // columns + 1, "col": index % columns + 1}
        nodes = sorted(set(route))
        path = np.array([env.positions[node] for node in route])
        figure.add_scatter(
            x=edge_x, y=edge_y, mode="lines", hoverinfo="skip",
            line={"color": theme["grid"], "width": 2}, **cell,
        )
        figure.add_scatter(
            x=path[:, 0], y=path[:, 1], mode="lines", hoverinfo="skip",
            line={"color": theme["blue"], "width": 2}, **cell,
        )
        figure.add_scatter(
            x=[env.positions[n][0] for n in nodes], y=[env.positions[n][1] for n in nodes],
            mode="markers", text=[str(n) for n in nodes],
            hovertemplate="Nœud %{text}<extra></extra>",
            marker={"size": 8, "color": theme["blue"],
                    "line": {"width": 1, "color": theme["surface"]}}, **cell,
        )
        start = env.positions[route[0]]
        figure.add_scatter(
            x=[start[0]], y=[start[1]], mode="markers",
            hovertemplate="Départ<extra></extra>",
            marker={"size": 14, "color": theme["orange"],
                    "line": {"width": 2, "color": theme["surface"]}}, **cell,
        )
        suffix = "" if index == 0 else str(index + 1)
        figure.update_yaxes(scaleanchor=f"x{suffix}", autorange="reversed", **cell)
    figure.update_xaxes(visible=False, fixedrange=True)
    figure.update_yaxes(visible=False, fixedrange=True)
    figure.update_annotations(font={"size": 13, "color": theme["ink"]})
    figure.update_layout(_layout(theme, 240 * rows + 40), showlegend=False)
    return figure


def benchmark_bars(summary, selected, theme):
    """Barres classées : la stratégie choisie en bleu, les autres en gris."""
    data = summary.sort_values("mean", ascending=False)
    figure = go.Figure(go.Bar(
        x=data["mean"], y=data["strategy"], orientation="h", width=0.5,
        marker={
            "color": [theme["blue"] if s == selected else theme["axis"] for s in data["strategy"]],
            "cornerradius": 4,
        },
        text=[f"{value:.1f}".replace(".", ",") for value in data["mean"]],
        textposition="outside", textfont={"color": theme["ink"]}, cliponaxis=False,
        customdata=data[["std"]],
        hovertemplate="%{y}<br>%{x:.2f} s ± %{customdata[0]:.2f}<extra></extra>",
    ))
    figure.update_layout(
        _layout(theme, 340),
        xaxis={
            "title": {"text": "Secondes (plus bas = meilleur)"}, "automargin": True, "rangemode": "tozero",
            "gridcolor": theme["grid"], "fixedrange": True,
        },
        yaxis={
            "tickfont": {"color": theme["ink"]}, "ticksuffix": "  ",
            "automargin": True, "fixedrange": True,
        },
    )
    return figure
