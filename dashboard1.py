#!/usr/bin/env python3
"""
Dashboard de visualisation - Plateforme decisionnelle Accidents Routiers
Lit les CSV exportes depuis Hive et affiche des graphiques interactifs.
Design: theme clair, cards, palette ambre / sarcelle / rouge.
"""

import os
import random
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc

# ---------------------------------------------------------
# Palette / theme partages avec assets/style.css
# ---------------------------------------------------------

AMBER = "#F5A623"
TEAL = "#14B8A6"
RED = "#E8434F"
TEXT = "#1B2333"
TEXT_MUTED = "#6B7280"
GRID = "#EEF0F4"
SEVERITY_SCALE = ["#14B8A6", "#F5A623", "#FF7A45", "#E8434F"]
CAUSE_PALETTE = ["#F5A623", "#14B8A6", "#E8434F", "#7C6FE8", "#5AB8F0", "#F0708C"]

PLOTLY_LAYOUT = dict(
    template="plotly_white",
    font=dict(family="Inter, sans-serif", color=TEXT, size=12.5),
    title_font=dict(family="Space Grotesk, sans-serif", size=15, color=TEXT),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    margin=dict(l=10, r=10, t=10, b=10),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=11)),
)

# ---------------------------------------------------------
# Chargement des donnees (avec gestion des fichiers manquants)
# ---------------------------------------------------------

def load_csv(path):
    if os.path.exists(path):
        try:
            return pd.read_csv(path)
        except Exception as e:
            print(f"Erreur lecture {path}: {e}")
            return None
    else:
        print(f"Fichier introuvable: {path}")
        return None


# --- Generateurs de donnees de demonstration (memes schemas que le pipeline Hive) ---

def demo_weather_severity():
    weathers = ["Ensoleille", "Pluie", "Brouillard", "Neige", "Nuageux"]
    severities = ["Legere", "Moderee", "Grave", "Mortelle"]
    base = {
        "Ensoleille": [40, 20, 8, 2], "Pluie": [30, 35, 20, 7],
        "Brouillard": [15, 25, 22, 10], "Neige": [10, 20, 25, 14], "Nuageux": [35, 22, 10, 3],
    }
    rows = [
        {"weather": w, "severity": s, "nb": base[w][i] + random.randint(0, 4)}
        for w in weathers for i, s in enumerate(severities)
    ]
    return pd.DataFrame(rows)


def demo_road_cond_severity():
    return pd.DataFrame([
        {"road_cond": "Seche", "avg_injuries": 1.2, "avg_fatalities": 0.08},
        {"road_cond": "Mouillee", "avg_injuries": 1.8, "avg_fatalities": 0.16},
        {"road_cond": "Verglacee", "avg_injuries": 2.6, "avg_fatalities": 0.34},
        {"road_cond": "Endommagee", "avg_injuries": 2.1, "avg_fatalities": 0.22},
    ])


def demo_alcohol_severity():
    return pd.DataFrame([
        {"severity": "Legere", "avg_alcohol": 0.12},
        {"severity": "Moderee", "avg_alcohol": 0.28},
        {"severity": "Grave", "avg_alcohol": 0.52},
        {"severity": "Mortelle", "avg_alcohol": 0.71},
    ])


def demo_time_cause():
    times = ["Matin", "Apres-midi", "Soir", "Nuit"]
    causes = ["Vitesse excessive", "Distraction", "Alcool", "Meteo", "Priorite non respectee"]
    rows = [
        {"time_day": t, "cause": c, "nb": random.randint(8, 38)}
        for t in times for c in causes
    ]
    return pd.DataFrame(rows)


IS_DEMO = False

df_weather = load_csv("weather_severity.csv")
df_road = load_csv("road_cond_severity.csv")
df_alcohol = load_csv("alcohol_severity.csv")
df_time = load_csv("time_cause.csv")

# Si un ou plusieurs fichiers manquent, on bascule sur des donnees de demonstration
# pour que le dashboard reste presentable (utile en developpement / demo).
if any(df is None for df in [df_weather, df_road, df_alcohol, df_time]):
    IS_DEMO = True
    df_weather = df_weather if df_weather is not None else demo_weather_severity()
    df_road = df_road if df_road is not None else demo_road_cond_severity()
    df_alcohol = df_alcohol if df_alcohol is not None else demo_alcohol_severity()
    df_time = df_time if df_time is not None else demo_time_cause()

# ---------------------------------------------------------
# Construction des graphiques
# ---------------------------------------------------------

figures = []

if df_weather is not None:
    fig1 = px.density_heatmap(
        df_weather, x="weather", y="severity", z="nb",
        color_continuous_scale=["#FFF7E8", AMBER, RED],
        text_auto=True,
    )
    fig1.update_layout(**PLOTLY_LAYOUT, height=300)
    fig1.update_traces(textfont=dict(color=TEXT, size=12))
    fig1.update_xaxes(title=None, gridcolor=GRID)
    fig1.update_yaxes(title=None, gridcolor=GRID)
    figures.append(("weather_severity", "Meteo x Gravite",
                     "Nombre d'accidents par condition meteo et niveau de gravite", fig1))

if df_road is not None:
    fig2 = go.Figure()
    fig2.add_bar(x=df_road["road_cond"], y=df_road["avg_injuries"], name="Blessures moyennes",
                 marker_color=TEAL, marker_line_width=0)
    fig2.add_bar(x=df_road["road_cond"], y=df_road["avg_fatalities"], name="Deces moyens",
                 marker_color=RED, marker_line_width=0)
    fig2.update_layout(**PLOTLY_LAYOUT, barmode="group", height=300,
                        bargap=0.3, bargroupgap=0.15)
    fig2.update_traces(marker_line_width=0, selector=dict(type="bar"))
    fig2.update_xaxes(title=None, gridcolor=GRID)
    fig2.update_yaxes(title=None, gridcolor=GRID, zeroline=False)
    figures.append(("road_cond", "Gravite par condition de route",
                     "Blessures et deces moyens selon l'etat de la chaussee", fig2))

if df_alcohol is not None:
    fig3 = px.bar(
        df_alcohol, x="severity", y="avg_alcohol", color="severity",
        text="avg_alcohol",
        color_discrete_sequence=SEVERITY_SCALE,
    )
    fig3.update_layout(**PLOTLY_LAYOUT, showlegend=False, height=300, bargap=0.45)
    fig3.update_traces(texttemplate="%{text:.2f}", textposition="outside", marker_line_width=0)
    fig3.update_xaxes(title=None, gridcolor=GRID)
    fig3.update_yaxes(title="g/L", gridcolor=GRID, zeroline=False)
    figures.append(("alcohol", "Alcoolemie moyenne par gravite",
                     "Niveau d'alcool moyen releve selon la gravite de l'accident", fig3))

if df_time is not None:
    fig4 = px.bar(
        df_time, x="time_day", y="nb", color="cause",
        barmode="stack",
        color_discrete_sequence=CAUSE_PALETTE,
    )
    fig4.update_layout(**PLOTLY_LAYOUT, height=300, bargap=0.35)
    fig4.update_traces(marker_line_width=0)
    fig4.update_xaxes(title=None, gridcolor=GRID)
    fig4.update_yaxes(title=None, gridcolor=GRID, zeroline=False)
    figures.append(("time_cause", "Causes par moment de la journee",
                     "Repartition empilee des causes d'accidents", fig4))

# ---------------------------------------------------------
# KPIs
# ---------------------------------------------------------

def build_kpis():
    cards = []

    total = int(df_time["nb"].sum()) if df_time is not None else None
    cards.append(("Accidents recenses", f"{total:,}".replace(",", " ") if total is not None else "—",
                   "Somme des occurrences agregees", "amber"))

    if df_road is not None and len(df_road):
        worst = df_road.sort_values("avg_fatalities", ascending=False).iloc[0]
        cards.append(("Condition la plus critique", str(worst["road_cond"]),
                       f"{worst['avg_fatalities']:.2f} deces moy. / accident", "red"))
    else:
        cards.append(("Condition la plus critique", "—", "", "red"))

    if df_alcohol is not None and len(df_alcohol):
        last = df_alcohol.iloc[-1]
        cards.append(("Alcoolemie moy. (gravite max.)", f"{last['avg_alcohol']:.2f} g/L",
                       "Sur l'echelle de gravite observee", "teal"))
    else:
        cards.append(("Alcoolemie moy. (gravite max.)", "—", "", "teal"))

    if df_time is not None and len(df_time):
        top_cause = df_time.groupby("cause")["nb"].sum().idxmax()
        cards.append(("Cause dominante", str(top_cause), "Toutes plages horaires confondues", "amber"))
    else:
        cards.append(("Cause dominante", "—", "", "amber"))

    return cards


def kpi_card(label, value, sub, color_class):
    return html.Div(className=f"kpi-card {color_class}", children=[
        html.Div(label, className="kpi-label"),
        html.Div(value, className="kpi-value"),
        html.Div(sub, className="kpi-sub"),
    ])


# ---------------------------------------------------------
# Application Dash
# ---------------------------------------------------------

app = Dash(__name__)
app.title = "Dashboard Accidents Routiers - Big Data"

if not figures:
    app.layout = html.Div(className="page", children=[
        html.Div(className="empty-state", children=[
            html.H1("Aucune donnee disponible"),
            html.P("Verifie que les fichiers CSV (weather_severity.csv, road_cond_severity.csv, "
                   "alcohol_severity.csv, time_cause.csv) sont bien presents dans le dossier "
                   "ou tu lances ce script."),
        ])
    ])
else:
    header = html.Div([
        html.Div("Projet Big Data · Analyse decisionnelle", className="eyebrow"),
        html.H1("Accidents routiers — Plateforme de visualisation", className="page-title"),
        html.P("Exploration des donnees nettoyees et agregees issues du pipeline distribue, "
               "pour l'aide a la decision en securite routiere.", className="page-subtitle"),
        html.Div(className="pipeline", children=[
            html.Span("HDFS", className="pipe-stage"),
            html.Span("→", className="pipe-arrow"),
            html.Span("MapReduce", className="pipe-stage"),
            html.Span("→", className="pipe-arrow"),
            html.Span("Hive", className="pipe-stage"),
            html.Span("→", className="pipe-arrow"),
            html.Span("Dashboard", className="pipe-stage active"),
        ]),
    ])

    banners = []
    if IS_DEMO:
        banners.append(html.Div(className="banner banner-demo", children=[
            html.Span("DEMO", className="banner-tag"),
            html.P([
                html.B("Donnees de demonstration — "),
                "un ou plusieurs fichiers CSV sont introuvables dans le dossier courant. "
                "Ce dashboard affiche des donnees generees aleatoirement en attendant tes exports Hive "
                "(weather_severity.csv, road_cond_severity.csv, alcohol_severity.csv, time_cause.csv).",
            ]),
        ]))


    kpi_row = html.Div(className="kpi-row", children=[kpi_card(*c) for c in build_kpis()])

    chart_cards = []
    for name, title, subtitle, fig in figures:
        chart_cards.append(html.Div(className="chart-card", children=[
            html.Div(title, className="chart-card-title"),
            html.Div(subtitle, className="chart-card-sub"),
            dcc.Graph(id=name, figure=fig, config={"displayModeBar": False}),
        ]))

    footer = html.Div(className="footer", children=[
        html.Div(className="chip-row", children=[
            html.Span(c, className="chip") for c in ["HDFS", "MapReduce", "Apache Hive", "Plotly Dash"]
        ]),
        html.Div("Plateforme decisionnelle · road_accident_dataset.csv", className="credit"),
    ])

    app.layout = html.Div(className="page", children=[
        header,
        html.Hr(className="divider"),
        *banners,
        kpi_row,
        html.Div(className="chart-grid", children=chart_cards),
        footer,
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)