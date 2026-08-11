# realtime/inference.py
"""
Logique d'inférence ML partagée pour le traitement des flux en direct.

Réutilise EXACTEMENT le même pipeline que le mode batch du dashboard
(utils/preprocessing.prepare_data + utils/predictor.predict + scaler
conditionnel pour KNN), appliqué ici à un flux unique produit en temps
réel par cicflowmeter au lieu d'un DataFrame CSV complet.
"""

import json
from pathlib import Path

import pandas as pd

from utils.preprocessing import prepare_data
from utils.predictor import predict as ml_predict

from realtime.field_mapping import flow_json_to_feature_row, extract_context
from realtime import db

LIVE_CONFIG_PATH = Path(__file__).resolve().parent / "live_config.json"
DEFAULT_MODEL = "Random Forest"
VALID_MODELS = ("Random Forest", "XGBoost", "KNN")


def get_active_model_name() -> str:
    """
    Lit le modèle actuellement sélectionné depuis live_config.json.
    Ce fichier peut être modifié à chaud par le dashboard (sélecteur de
    modèle dans l'onglet Temps Réel) : le changement est pris en compte
    au flux suivant, sans redémarrage.
    """
    try:
        with open(LIVE_CONFIG_PATH, "r") as f:
            name = json.load(f).get("model", DEFAULT_MODEL)
            if name in VALID_MODELS:
                return name
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return DEFAULT_MODEL


def set_active_model_name(name: str) -> None:
    if name not in VALID_MODELS:
        raise ValueError(f"Modèle inconnu : {name}")
    with open(LIVE_CONFIG_PATH, "w") as f:
        json.dump({"model": name}, f)


def build_flow_processor(models_dict: dict):
    """
    Construit et retourne une fonction `process(flow_json: dict) -> None`
    à brancher sur le moteur de capture (CaptureEngine.start) ou sur le
    serveur HTTP optionnel (prediction_server.py).

    Pour chaque flux terminé :
      1. alignement des 78 features sur celles attendues par le modèle
      2. prétraitement (prepare_data, identique au mode batch)
      3. scaling conditionnel (KNN uniquement, comme dans app.py)
      4. prédiction + score de confiance (predict_proba si disponible)
      5. journalisation dans SQLite (realtime/live_flows.db)
    """
    features = models_dict["Features"]

    def process(flow_json: dict) -> None:
        model_name = get_active_model_name()
        model = models_dict[model_name]

        row = flow_json_to_feature_row(flow_json, features)
        raw_df = pd.DataFrame([row])
        prepared_df = prepare_data(raw_df, features)

        if model_name == "KNN":
            X_input = models_dict["Scaler"].transform(prepared_df)
        else:
            X_input = prepared_df

        pred_encoded = ml_predict(model, X_input)
        pred_label = models_dict["LabelEncoder"].inverse_transform(pred_encoded)[0]

        confidence = None
        if hasattr(model, "predict_proba"):
            proba = model.predict_proba(X_input)[0]
            confidence = round(float(max(proba)) * 100, 2)

        ctx = extract_context(flow_json)
        db.insert_flow(ctx, model_name, pred_label, confidence)

        if pred_label != "BENIGN":
            print(
                f"🚨 ALERTE {pred_label} ({confidence}%) — "
                f"{ctx.get('src_ip')}:{ctx.get('src_port')} → "
                f"{ctx.get('dst_ip')}:{ctx.get('dst_port')} "
                f"[{ctx.get('protocol_name')}] — modèle: {model_name}"
            )

    return process
