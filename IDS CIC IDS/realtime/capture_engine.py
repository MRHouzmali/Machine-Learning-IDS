# realtime/capture_engine.py
"""
Moteur de capture réseau en direct, intégré au process Streamlit.

Contrairement à une architecture "CLI cicflowmeter -> HTTP -> serveur Flask",
ce module pilote directement l'objet `FlowSession` de `cicflowmeter` depuis
Python : chaque flux détecté par cicflowmeter (mêmes 78 features que le
dataset CIC-IDS2017 utilisé à l'entraînement) est transmis, en mémoire,
à une fonction callback (voir realtime/inference.py) qui exécute la
prédiction ML et journalise le résultat.

Ça permet d'avoir UN SEUL dashboard qui démarre/arrête lui-même la capture
(boutons Start/Stop), sans terminal séparé ni serveur HTTP.

⚠️ La capture de paquets nécessite des privilèges administrateur/root et
   Npcap (Windows) ou libpcap (Linux/Mac) installé.
"""

import platform
import threading
import time

CICFLOWMETER_AVAILABLE = True
IMPORT_ERROR = None

try:
    from cicflowmeter.sniffer import create_sniffer
except Exception as e:  # ImportError ou erreur liée à Npcap/scapy manquant
    CICFLOWMETER_AVAILABLE = False
    IMPORT_ERROR = str(e)

GC_INTERVAL = 1.0  # secondes, même valeur que cicflowmeter.sniffer


class CallbackWriter:
    """
    Se substitue au CSVWriter/HttpWriter interne de cicflowmeter : au lieu
    d'écrire dans un fichier ou une requête HTTP, appelle directement une
    fonction Python avec le dict de features du flux terminé.
    """

    def __init__(self, callback):
        self.callback = callback

    def write(self, data: dict) -> None:
        try:
            self.callback(data)
        except Exception as e:
            print(f"[CaptureEngine] Erreur dans le traitement du flux : {e}")


class CaptureEngine:
    """
    Singleton applicatif (instancié une fois via st.cache_resource côté
    app.py) qui pilote le cycle de vie de la capture live.
    """

    def __init__(self):
        self.sniffer = None
        self.session = None
        self._gc_thread = None
        self._gc_stop = None
        self.running = False
        self.interface = None
        self.started_at = None
        self.flows_processed = 0

    def start(self, interface: str, on_flow_callback):
        if not CICFLOWMETER_AVAILABLE:
            raise RuntimeError(
                f"cicflowmeter/scapy indisponible : {IMPORT_ERROR}. "
                f"Installe les dépendances (`pip install -r requirements.txt`) "
                f"et Npcap (Windows) / libpcap (Linux, Mac)."
            )
        if self.running:
            return

        def counted_callback(data: dict):
            self.flows_processed += 1
            on_flow_callback(data)

        import os
        sniffer, session = create_sniffer(
            input_file=None,
            input_interface=interface,
            output_mode="csv",
            output=os.devnull,  # jamais réellement utilisé : on remplace le writer juste après
            fields=None,
            verbose=False,
        )
        # On remplace le writer CSV interne par notre callback Python direct
        session.output_writer = CallbackWriter(counted_callback)

        self._gc_stop = threading.Event()

        def _gc_loop():
            while not self._gc_stop.wait(GC_INTERVAL):
                try:
                    session.garbage_collect(time.time())
                except Exception as e:
                    print(f"[CaptureEngine] Erreur GC périodique : {e}")

        self._gc_thread = threading.Thread(target=_gc_loop, name="ids-flow-gc", daemon=True)
        self._gc_thread.start()

        sniffer.start()

        self.sniffer = sniffer
        self.session = session
        self.interface = interface
        self.running = True
        self.started_at = time.time()
        self.flows_processed = 0

    def stop(self):
        if not self.running:
            return
        try:
            if self._gc_stop:
                self._gc_stop.set()
            if self.sniffer:
                self.sniffer.stop()
            if self.session:
                self.session.flush_flows()
        finally:
            self.running = False
            self.sniffer = None
            self.session = None
            self.interface = None
            self.started_at = None

    def get_error(self):
        """Retourne la dernière exception levée par le thread de sniffing, s'il y en a une."""
        if self.sniffer is not None:
            exc = getattr(self.sniffer, "exception", None)
            if exc:
                return str(exc)
        return None

    def is_alive(self) -> bool:
        """Vérifie que le thread de sniffing tourne toujours (détecte un crash silencieux)."""
        if not self.running or self.sniffer is None or self.sniffer.thread is None:
            return False
        return self.sniffer.thread.is_alive()

    @staticmethod
    def list_interfaces():
        """Retourne [{'name': ..., 'description': ...}, ...] pour peupler un sélecteur."""
        results = []
        try:
            if platform.system() == "Windows":
                try:
                    from scapy.arch.windows import get_windows_if_list
                except ImportError:
                    from scapy.all import get_windows_if_list
                for iface in get_windows_if_list():
                    results.append({
                        "name": iface.get("name"),
                        "description": iface.get("description", "") or "",
                    })
            else:
                from scapy.all import get_if_list
                for name in get_if_list():
                    results.append({"name": name, "description": ""})
        except Exception as e:
            print(f"[CaptureEngine] Impossible de lister les interfaces : {e}")
        return results
