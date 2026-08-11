# 🔴 Guide — IDS Temps Réel (dashboard unique, Windows)

Ce dashboard **capture lui-même** le trafic réseau et exécute les modèles
ML dessus, en direct, avec les **mêmes 78 features** (CIC-IDS2017) que
celles utilisées à l'entraînement. Pas de terminal séparé, pas de serveur
externe : tout se pilote depuis l'interface Streamlit (boutons
Démarrer/Arrêter).

## 1. Comment ça marche

```
┌───────────────────┐  paquets réseau  ┌───────────────────────────────────────────┐
│  Ta carte réseau   │ ────────────────▶│  app.py (Streamlit)                        │
│  (Wi-Fi/Ethernet)  │   (Npcap/scapy)   │                                             │
└───────────────────┘                   │  realtime/capture_engine.py                │
                                         │   └─ pilote directement la FlowSession     │
                                         │      de cicflowmeter (mêmes 78 features    │
                                         │      que le dataset CIC-IDS2017)           │
                                         │                                             │
                                         │  realtime/inference.py                     │
                                         │   └─ reçoit chaque flux terminé en mémoire │
                                         │      (pas d'HTTP) → prepare_data() →       │
                                         │      scaler conditionnel → predict() →     │
                                         │      décodage du label                     │
                                         │                                             │
                                         │  realtime/db.py (SQLite)                   │
                                         │   └─ journalise chaque flux/alerte         │
                                         │                                             │
                                         │  Onglet "🔴 Capture Temps Réel"            │
                                         │   └─ relit la base et s'auto-rafraîchit    │
                                         └───────────────────────────────────────────┘
```

- **`cicflowmeter`** reconstruit, flux par flux, les mêmes 78 statistiques
  (durée, IAT, flags TCP, tailles de paquets, sous-flux, etc.) que celles
  du dataset CIC-IDS2017 utilisé pour entraîner `random_forest_ids.pkl`,
  `xgboost_ids.pkl` et `knn_ids.pkl`.
- Chaque flux terminé est transmis **directement en mémoire** (aucun HTTP,
  aucun fichier intermédiaire) à `realtime/inference.py`, qui réutilise
  **exactement** `utils/preprocessing.py` et `utils/predictor.py` — le
  même code que le mode batch CSV.
- Le résultat est stocké dans `realtime/live_flows.db` (SQLite), relu en
  continu par le dashboard.

Aucun de tes fichiers `models/*.pkl`, `utils/*.py` n'a été modifié : le
temps réel réutilise ton pipeline existant tel quel.

## 2. Prérequis (une seule fois)

### a) Npcap (driver de capture, Windows)
https://npcap.com/#download — coche **"Install Npcap in WinPcap
API-compatible Mode"** pendant l'installation.

### b) Dépendances Python
```powershell
cd "IDS CIC IDS"
pip install -r requirements.txt
```

## 3. Lancer le dashboard

⚠️ **La capture réseau nécessite les droits administrateur.** Ouvre
PowerShell (ou l'invite de commandes) **en tant qu'administrateur**, puis :

```powershell
cd "chemin\vers\IDS CIC IDS"
streamlit run app.py
```

Ou double-clique sur `realtime/start_dashboard.bat` → clic droit → **"Exécuter
en tant qu'administrateur"**.

## 4. Utiliser la capture en direct

1. Dans la barre latérale, choisis le mode **"🔴 Capture Temps Réel"**
   (sélectionné par défaut).
2. Choisis ton **interface réseau** (ta carte Wi-Fi ou Ethernet active) dans
   la liste déroulante.
3. Choisis le **modèle ML actif** (Random Forest, XGBoost ou KNN) — modifiable
   à tout moment, même pendant que la capture tourne.
4. Clique sur **▶️ Démarrer**. Le statut passe à 🟢 "Capture active".
5. Génère du trafic (navigue sur le web, etc.) : les flux et alertes
   apparaissent dans le tableau et les graphiques, avec auto-rafraîchissement
   toutes les 3 secondes.
6. Clique sur **⏹️ Arrêter** pour stopper proprement la capture.

## 5. Astuces & réglages

- **Changer de modèle en direct** : pris en compte au flux suivant, pas
  besoin d'arrêter/relancer la capture.
- **Vider l'historique** : bouton "🗑️ Vider l'historique" (supprime le
  contenu de `realtime/live_flows.db`).
- **Timeout des flux** : `cicflowmeter` clôture un flux après ~1s
  d'inactivité ou 5s d'activité continue — les alertes arrivent donc
  quasiment en temps réel, flux par flux.
- **Beaucoup de faux positifs au démarrage ?** C'est normal : les modèles
  ont été entraînés sur CIC-IDS2017 (trafic simulé en laboratoire), pas
  sur ton trafic personnel. Certains flux HTTPS "normaux" peuvent
  statistiquement ressembler à des patterns d'attaque du dataset. Pour un
  vrai déploiement, il faudrait recalibrer/ré-entraîner sur un échantillon
  de ton propre trafic bénin.

## 6. Dépannage

| Problème | Cause probable | Solution |
|---|---|---|
| "❌ La capture réseau n'est pas disponible" au chargement | `cicflowmeter`/`scapy` non installés | `pip install -r requirements.txt` |
| Aucune interface dans la liste déroulante | Npcap absent, ou pas en administrateur | Installe Npcap, relance PowerShell en admin |
| Le statut passe à 🔴 "thread arrêté de façon inattendue" juste après Démarrer | Pas de droits admin, ou Npcap mal configuré | Relance `streamlit run app.py` depuis un terminal administrateur |
| Aucun flux n'apparaît après Démarrer | Pas de trafic généré, ou mauvaise interface sélectionnée | Navigue sur le web ; vérifie que l'interface choisie est bien celle utilisée pour sortir sur Internet |
| Le firewall Windows bloque | Antivirus/pare-feu bloque la capture | Autorise Python/Npcap dans le pare-feu Windows |

## 7. Mode avancé (optionnel) : architecture distribuée

Si un jour tu veux capturer sur une machine et afficher le dashboard sur
une autre, `realtime/prediction_server.py` (serveur Flask autonome) reste
disponible et réutilise la même logique (`realtime/inference.py`). Ce
n'est **pas nécessaire** pour un usage sur un seul poste — le dashboard
intégré (section 3-4 ci-dessus) suffit.

## 8. Pour aller plus loin (pistes)

- Alerte sonore / notification Windows sur détection d'attaque.
- Export/API REST des alertes pour intégration SIEM.
- Blocage automatique (règle pare-feu) sur IP source malveillante
  récurrente — **avec prudence**, pour éviter l'auto-DoS sur faux positifs.
- Ré-entraînement périodique sur le trafic capturé pour réduire les faux
  positifs propres à ton environnement.
