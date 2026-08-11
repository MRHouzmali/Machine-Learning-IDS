# utils/metrics.py

import pandas as pd

def calculate_metrics(df: pd.DataFrame) -> dict:
    """
    Calculer les indicateurs clés de performance (KPIs) de détection.
    """
    total_flows = len(df)
    
    if "Prediction" not in df.columns:
        return {}

    normal_flows = int((df["Prediction"] == "BENIGN").sum())
    attack_flows = total_flows - normal_flows
    attack_rate = round((attack_flows / total_flows) * 100, 2) if total_flows > 0 else 0.0

    # Most frequent attack type (excluding BENIGN)
    attacks_only = df[df["Prediction"] != "BENIGN"]
    if not attacks_only.empty:
        most_frequent_attack = attacks_only["Prediction"].mode()[0]
    else:
        most_frequent_attack = "Aucune (100% Sûr)"

    return {
        "total_flows": total_flows,
        "normal_flows": normal_flows,
        "attack_flows": attack_flows,
        "attack_rate": attack_rate,
        "most_frequent_attack": most_frequent_attack
    }