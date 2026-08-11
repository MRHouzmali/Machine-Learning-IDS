import streamlit as st
import pandas as pd
import numpy as np
import time
import threading
from collections import defaultdict
from scapy.all import sniff, IP, TCP, UDP, ICMP, Ether, Raw
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# =============================================
# 1. Initialisation de l'état de session
# =============================================
if 'packets' not in st.session_state:
    st.session_state.packets = []          # Liste brute des paquets (dict)
    st.session_state.capturing = False
    st.session_state.stop_capture = False
    st.session_state.packet_count = 0

# =============================================
# 2. Fonctions de capture (thread)
# =============================================
def packet_callback(pkt):
    """Callback appelé pour chaque paquet capturé."""
    if st.session_state.stop_capture:
        return
    try:
        # Extraction des champs de base
        ip = pkt[IP]
        proto = ip.proto
        proto_name = {1: 'ICMP', 6: 'TCP', 17: 'UDP'}.get(proto, 'Other')
        src = ip.src
        dst = ip.dst
        length = len(pkt)
        timestamp = pkt.time

        # Ports source/destination pour TCP/UDP
        sport = None
        dport = None
        if proto in [6, 17]:
            sport = pkt[proto].sport
            dport = pkt[proto].dport

        packet_info = {
            'timestamp': timestamp,
            'src': src,
            'dst': dst,
            'proto': proto_name,
            'sport': sport,
            'dport': dport,
            'length': length
        }
        st.session_state.packets.append(packet_info)
        st.session_state.packet_count += 1
    except Exception as e:
        # Ignorer les paquets qui ne sont pas IP
        pass

def start_capture(interface, duration, filter_str):
    """Lance la capture dans un thread séparé."""
    st.session_state.capturing = True
    st.session_state.stop_capture = False
    st.session_state.packets = []
    st.session_state.packet_count = 0

    # sniff avec timeout
    sniff(iface=interface, filter=filter_str, prn=packet_callback, timeout=duration)
    st.session_state.capturing = False

# =============================================
# 3. Fonctions d'extraction de flux
# =============================================
def compute_flows(packets_df):
    """Agrège les paquets en flux (5-tuple) et calcule les features de base."""
    if packets_df.empty:
        return pd.DataFrame()
    
    # Grouper par (src, dst, proto, sport, dport)
    flows = []
    grouped = packets_df.groupby(['src', 'dst', 'proto', 'sport', 'dport'])
    for (src, dst, proto, sport, dport), group in grouped:
        flow = {
            'src': src,
            'dst': dst,
            'proto': proto,
            'sport': sport,
            'dport': dport,
            'packet_count': len(group),
            'total_bytes': group['length'].sum(),
            'start_time': group['timestamp'].min(),
            'end_time': group['timestamp'].max(),
            'duration': group['timestamp'].max() - group['timestamp'].min(),
            'avg_pkt_size': group['length'].mean(),
            'std_pkt_size': group['length'].std() if len(group) > 1 else 0,
        }
        # Ajouter d'autres features si besoin (IAT, flags...)
        flows.append(flow)
    return pd.DataFrame(flows)

def predict_flow(flow_features):
    """
    Placeholder pour le modèle ML.
    Prend un dictionnaire de features et retourne 'BENIGN' ou 'ATTACK'.
    """
    # À remplacer par votre modèle chargé (XGBoost, etc.)
    return 'BENIGN'  # ou 'ATTACK'

# =============================================
# 4. Interface Streamlit
# =============================================
st.set_page_config(page_title="IDS Dashboard - Network Capture", layout="wide")
st.title("🛡️ IDS - Network Capture & Analysis")

# --- Barre latérale : paramètres de capture ---
with st.sidebar:
    st.header("⚙️ Capture Settings")
    interface = st.text_input("Interface réseau (ex: eth0, Wi-Fi)", "Wi-Fi")
    duration = st.slider("Durée de capture (secondes)", min_value=5, max_value=120, value=30)
    filter_str = st.text_input("Filtre BPF (optionnel)", value="")
    
    col1, col2 = st.columns(2)
    with col1:
        start_btn = st.button("▶️ Start Capture", use_container_width=True)
    with col2:
        stop_btn = st.button("⏹ Stop Capture", use_container_width=True)
    
    if stop_btn:
        st.session_state.stop_capture = True
        st.session_state.capturing = False

# --- Lancement de la capture ---
if start_btn and not st.session_state.capturing:
    # Démarrer la capture dans un thread
    thread = threading.Thread(target=start_capture, args=(interface, duration, filter_str))
    thread.daemon = True
    thread.start()

# --- Zone principale ---
# Afficher l'état
if st.session_state.capturing:
    st.success("🟢 Capture en cours...")
else:
    st.info("⏸ Capture arrêtée")

# Barre de progression (nombre de paquets)
if st.session_state.packet_count > 0:
    st.progress(min(st.session_state.packet_count / 100, 1.0), text=f"Paquets capturés : {st.session_state.packet_count}")

# --- Conversion des paquets en DataFrame ---
if st.session_state.packets:
    df_packets = pd.DataFrame(st.session_state.packets)
    df_packets['timestamp'] = pd.to_datetime(df_packets['timestamp'], unit='s')
else:
    df_packets = pd.DataFrame()

# =============================================
# 5. Statistiques globales
# =============================================
if not df_packets.empty:
    total_packets = len(df_packets)
    total_tcp = len(df_packets[df_packets['proto'] == 'TCP'])
    total_udp = len(df_packets[df_packets['proto'] == 'UDP'])
    total_icmp = len(df_packets[df_packets['proto'] == 'ICMP'])
    # Calcul du débit approximatif (bytes/sec)
    time_span = df_packets['timestamp'].max() - df_packets['timestamp'].min()
    time_span_sec = time_span.total_seconds() if time_span.total_seconds() > 0 else 1
    total_bytes = df_packets['length'].sum()
    rate = total_bytes / time_span_sec  # bytes/s

    # Flows
    flows_df = compute_flows(df_packets)
    total_flows = len(flows_df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Paquets", f"{total_packets:,}")
    col2.metric("🌊 Flows", f"{total_flows:,}")
    col3.metric("🔹 TCP", f"{total_tcp:,}")
    col4.metric("🔸 UDP", f"{total_udp:,}")
    
    st.metric("📈 Débit", f"{rate/1024:.2f} KB/s")
else:
    st.info("Aucun paquet capturé pour le moment.")

# =============================================
# 6. Tableau des paquets (20 derniers)
# =============================================
st.subheader("📋 Derniers paquets")
if not df_packets.empty:
    st.dataframe(df_packets[['timestamp', 'src', 'dst', 'proto', 'sport', 'dport', 'length']].tail(20))
else:
    st.write("Aucun paquet affiché.")

# =============================================
# 7. Graphiques
# =============================================
if not df_packets.empty:
    st.subheader("📊 Visualisation du trafic")
    col1, col2 = st.columns(2)
    
    # Traffic Rate (série temporelle)
    with col1:
        df_time = df_packets.set_index('timestamp').resample('1s').size().reset_index()
        df_time.columns = ['timestamp', 'packet_count']
        fig_rate = px.line(df_time, x='timestamp', y='packet_count', title="Taux de paquets (par seconde)")
        st.plotly_chart(fig_rate, use_container_width=True)

    # Distribution par protocole
    with col2:
        proto_counts = df_packets['proto'].value_counts().reset_index()
        proto_counts.columns = ['proto', 'count']
        fig_proto = px.pie(proto_counts, names='proto', values='count', title="Répartition par protocole")
        st.plotly_chart(fig_proto, use_container_width=True)

    # Top sources et destinations
    col3, col4 = st.columns(2)
    with col3:
        top_src = df_packets['src'].value_counts().head(5).reset_index()
        top_src.columns = ['IP', 'count']
        fig_src = px.bar(top_src, x='IP', y='count', title="Top 5 sources")
        st.plotly_chart(fig_src, use_container_width=True)
    with col4:
        top_dst = df_packets['dst'].value_counts().head(5).reset_index()
        top_dst.columns = ['IP', 'count']
        fig_dst = px.bar(top_dst, x='IP', y='count', title="Top 5 destinations")
        st.plotly_chart(fig_dst, use_container_width=True)

# =============================================
# 8. Détection ML (placeholder)
# =============================================
st.subheader("🧠 Détection Machine Learning")
if not df_packets.empty and len(flows_df) > 0:
    # Appliquer le modèle sur les flux
    # Pour l'exemple, on ajoute une colonne 'prediction' aléatoire
    # Remplacez par votre vraie prédiction
    flows_df['prediction'] = flows_df.apply(lambda row: predict_flow(row.to_dict()), axis=1)
    st.dataframe(flows_df[['src', 'dst', 'proto', 'packet_count', 'total_bytes', 'duration', 'prediction']])
    
    # Compter les alertes
    alert_count = len(flows_df[flows_df['prediction'] == 'ATTACK'])
    st.metric("🚨 Alertes détectées", alert_count)
else:
    st.write("En attente de données pour la détection.")

# =============================================
# 9. Bouton pour réinitialiser
# =============================================
if st.button("🗑️ Effacer les données"):
    st.session_state.packets = []
    st.session_state.packet_count = 0
    st.experimental_rerun()