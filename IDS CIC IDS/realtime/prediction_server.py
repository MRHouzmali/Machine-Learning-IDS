# realtime/prediction_server.py
"""
Serveur HTTP OPTIONNEL, utile uniquement si tu préfères une architecture
distribuée (ex: capture sur une machine, dashboard sur une autre) via
`cicflowmeter -i <iface> -u http://<ip_serveur>:8000/predict`.

⚠️ Pour un usage standard sur un seul poste, ce n'est PAS nécessaire :
le nouveau dashboard (app.py, onglet "Capture Temps Réel") capture et
prédit directement en interne via realtime/capture_engine.py, avec de
simples boutons Start/Stop. Ce serveur reste disponible pour les cas
avancés uniquement.
"""

import sys
from pathlib import Path
from flask import Flask, request, jsonify

sys.path.append(str(Path(__file__).resolve().parent.parent))

from utils.loader import load_models
from realtime.inference import build_flow_processor, get_active_model_name
from realtime import db

app = Flask(__name__)

print("📦 Chargement des modèles ML...")
models_dict = load_models()
process_flow = build_flow_processor(models_dict)
print(f"✅ {len(models_dict['Features'])} features chargées.")

db.init_db()


@app.route("/predict", methods=["POST"])
def predict_flow():
    flow_json = request.get_json(force=True, silent=True)
    if not flow_json:
        return jsonify({"error": "JSON invalide ou vide"}), 400
    try:
        process_flow(flow_json)
        return jsonify({"status": "ok", "model": get_active_model_name()}), 200
    except Exception as e:
        print(f"⚠️ Erreur de prédiction : {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "active_model": get_active_model_name()}), 200


if __name__ == "__main__":
    print("🚀 Serveur de prédiction IDS (mode distribué) démarré sur http://0.0.0.0:8000")
    app.run(host="0.0.0.0", port=8000, debug=False)
