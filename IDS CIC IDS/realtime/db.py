# realtime/db.py
"""
Petite couche de persistance SQLite pour le monitoring temps réel.

Le serveur de prédiction (`prediction_server.py`) écrit une ligne par flux
analysé. Le dashboard Streamlit (`app.py`, onglet Temps Réel) lit cette
base en continu (auto-refresh) pour afficher les alertes en direct.

SQLite est utilisé (plutôt qu'un fichier CSV) pour supporter proprement
les écritures/lectures concurrentes entre le process serveur et le
process Streamlit.
"""

import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "live_flows.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS flows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    received_at TEXT NOT NULL,
    src_ip TEXT,
    dst_ip TEXT,
    src_port INTEGER,
    dst_port INTEGER,
    protocol TEXT,
    model_used TEXT,
    prediction TEXT,
    confidence REAL,
    is_attack INTEGER
);
"""


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL;")  # meilleure gestion multi-process
    return conn


def init_db():
    conn = get_conn()
    conn.execute(SCHEMA)
    conn.commit()
    conn.close()


def insert_flow(ctx: dict, model_used: str, prediction: str, confidence: float):
    conn = get_conn()
    conn.execute(
        """INSERT INTO flows
           (received_at, src_ip, dst_ip, src_port, dst_port, protocol,
            model_used, prediction, confidence, is_attack)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            datetime.now().isoformat(timespec="seconds"),
            ctx.get("src_ip"),
            ctx.get("dst_ip"),
            ctx.get("src_port"),
            ctx.get("dst_port"),
            ctx.get("protocol_name"),
            model_used,
            prediction,
            float(confidence) if confidence is not None else None,
            0 if prediction == "BENIGN" else 1,
        ),
    )
    conn.commit()
    conn.close()


def get_recent(limit: int = 200):
    conn = get_conn()
    conn.row_factory = sqlite3.Row
    rows = conn.execute(
        "SELECT * FROM flows ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stats():
    conn = get_conn()
    total = conn.execute("SELECT COUNT(*) FROM flows").fetchone()[0]
    attacks = conn.execute("SELECT COUNT(*) FROM flows WHERE is_attack=1").fetchone()[0]
    by_type = conn.execute(
        """SELECT prediction, COUNT(*) as cnt FROM flows
           WHERE is_attack=1 GROUP BY prediction ORDER BY cnt DESC"""
    ).fetchall()
    conn.close()
    return {
        "total_flows": total,
        "attack_flows": attacks,
        "benign_flows": total - attacks,
        "attack_rate": round((attacks / total) * 100, 2) if total else 0.0,
        "by_type": [{"type": r[0], "count": r[1]} for r in by_type],
    }


def clear_flows():
    conn = get_conn()
    conn.execute("DELETE FROM flows")
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Base initialisée : {DB_PATH}")
