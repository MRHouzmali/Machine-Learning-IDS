# utils/loader.py

from pathlib import Path
import joblib

# Utiliser le chemin absolu basé sur la racine du projet
BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"

def load_models():
    """
    Charger l'ensemble des modèles ML et des objets de prétraitement.
    """
    try:
        return {
            "Random Forest": joblib.load(MODELS_DIR / "random_forest_ids.pkl"),
            "XGBoost": joblib.load(MODELS_DIR / "xgboost_ids.pkl"),
            "KNN": joblib.load(MODELS_DIR / "knn_ids.pkl"),
            "Scaler": joblib.load(MODELS_DIR / "scaler.pkl"),
            "Features": joblib.load(MODELS_DIR / "features.pkl"),
            "LabelEncoder": joblib.load(MODELS_DIR / "label_encoder.pkl"),
        }
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Fichier modèle introuvable dans {MODELS_DIR}: {e.filename}")
    except Exception as e:
        raise RuntimeError(f"Erreur lors du chargement des modèles : {e}")