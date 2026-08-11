# utils/charts.py

import plotly.express as px
import pandas as pd

def plot_attack_pie(df: pd.DataFrame):
    """
    Générer un Pie Chart interactif (BENIGN vs Attaques).
    """
    counts = df["Prediction"].apply(lambda x: "BENIGN" if x == "BENIGN" else "Attaque").value_counts()
    
    fig = px.pie(
        values=counts.values,
        names=counts.index,
        title="<b>Répartition Globale : Normal vs Attaques</b>",
        color=counts.index,
        color_discrete_map={"BENIGN": "#10B981", "Attaque": "#EF4444"},
        hole=0.4
    )
    fig.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=350)
    return fig


def plot_attack_distribution(df: pd.DataFrame):
    """
    Générer un Bar Chart interactif pour les types d'attaques spécifiques.
    """
    attacks_df = df[df["Prediction"] != "BENIGN"]
    
    if attacks_df.empty:
        return None

    attack_counts = attacks_df["Prediction"].value_counts().reset_index()
    attack_counts.columns = ["Type d'attaque", "Nombre"]

    fig = px.bar(
        attack_counts,
        x="Type d'attaque",
        y="Nombre",
        color="Type d'attaque",
        title="<b>Distribution Spécifique des Attaques Détectées</b>",
        text_auto=True,
        color_discrete_sequence=px.colors.qualitative.Set1
    )
    fig.update_layout(margin=dict(t=40, b=10, l=10, r=10), height=350, showlegend=False)
    return fig