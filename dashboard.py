#!/usr/bin/env python3
"""
Dashboard de visualisation - Plateforme décisionnelle Accidents Routiers
Lit les CSV exportés depuis Hive et affiche des graphiques interactifs.
"""

import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc

# ---------------------------------------------------------
# Chargement des données (avec gestion des fichiers manquants)
# ---------------------------------------------------------

def load_csv(path):
    if os.path.exists(path):
        try:
            df = pd.read_csv(path)
            return df
        except Exception as e:
            print(f"Erreur lecture {path}: {e}")
            return None
    else:
        print(f"Fichier introuvable: {path}")
        return None

df_weather = load_csv("weather_severity.csv")
df_road = load_csv("road_cond_severity.csv")
df_alcohol = load_csv("alcohol_severity.csv")
df_time = load_csv("time_cause.csv")

# ---------------------------------------------------------
# Construction des graphiques
# ---------------------------------------------------------

figures = []

if df_weather is not None:
    fig1 = px.density_heatmap(
        df_weather, x="weather", y="severity", z="nb",
        color_continuous_scale="Reds",
        title="Nombre d'accidents par météo et gravité",
        text_auto=True
    )
    fig1.update_layout(template="plotly_white")
    figures.append(("weather_severity", fig1))

if df_road is not None:
    fig2 = go.Figure()
    fig2.add_bar(x=df_road["road_cond"], y=df_road["avg_injuries"], name="Blessures moyennes")
    fig2.add_bar(x=df_road["road_cond"], y=df_road["avg_fatalities"], name="Décès moyens")
    fig2.update_layout(
        title="Gravité moyenne par condition de route",
        barmode="group", template="plotly_white",
        xaxis_title="Condition de route", yaxis_title="Moyenne"
    )
    figures.append(("road_cond", fig2))

if df_alcohol is not None:
    fig3 = px.bar(
        df_alcohol, x="severity", y="avg_alcohol", color="severity",
        title="Niveau d'alcool moyen selon la gravité de l'accident",
        text="avg_alcohol"
    )
    fig3.update_layout(template="plotly_white", showlegend=False)
    figures.append(("alcohol", fig3))

if df_time is not None:
    fig4 = px.bar(
        df_time, x="time_day", y="nb", color="cause",
        title="Répartition des causes d'accidents par moment de la journée",
        barmode="stack"
    )
    fig4.update_layout(template="plotly_white")
    figures.append(("time_cause", fig4))

# ---------------------------------------------------------
# Application Dash
# ---------------------------------------------------------

app = Dash(__name__)
app.title = "Dashboard Accidents Routiers - Big Data"

if not figures:
    app.layout = html.Div([
        html.H1("Aucune donnée disponible"),
        html.P("Vérifie que les fichiers CSV (weather_severity.csv, road_cond_severity.csv, "
               "alcohol_severity.csv, time_cause.csv) sont bien présents dans le dossier "
               "où tu lances ce script.")
    ], style={"fontFamily": "Arial", "padding": "40px", "textAlign": "center"})
else:
    children = [
        html.H1("Plateforme décisionnelle - Analyse des accidents routiers",
                style={"textAlign": "center", "color": "#2c3e50"}),
        html.P(
            "Source : dataset road_accident_dataset.csv | Pipeline : HDFS → MapReduce → Hive",
            style={"textAlign": "center", "color": "#7f8c8d", "marginBottom": "10px"}
        ),
        html.P(
            "⚠️ Note méthodologique : ce dataset étant synthétique (généré aléatoirement), "
            "les corrélations observées entre facteurs et gravité sont limitées. "
            "La démarche Big Data (ingestion, nettoyage, modélisation, analyse) reste "
            "pleinement valide et reproductible sur un dataset réel.",
            style={"textAlign": "center", "color": "#c0392b", "fontStyle": "italic",
                   "maxWidth": "800px", "margin": "0 auto 30px auto"}
        ),
    ]
    for name, fig in figures:
        children.append(dcc.Graph(id=name, figure=fig, style={"marginBottom": "40px"}))

    app.layout = html.Div(
        children,
        style={"fontFamily": "Arial", "padding": "30px", "backgroundColor": "#f4f6f7"}
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)