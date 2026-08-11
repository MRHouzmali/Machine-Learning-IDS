# realtime/list_interfaces.py
"""
Affiche la liste des interfaces réseau disponibles sur la machine
Windows, avec le nom exact à utiliser dans :

    cicflowmeter -i "<nom>" -u http://127.0.0.1:8000/predict

Utilisation :
    python realtime\\list_interfaces.py
"""

try:
    from scapy.arch.windows import get_windows_if_list
except ImportError:
    from scapy.all import get_windows_if_list

if __name__ == "__main__":
    interfaces = get_windows_if_list()
    if not interfaces:
        print("Aucune interface trouvée. Vérifie que Npcap est bien installé "
              "(https://npcap.com/#download) et que tu exécutes ce script "
              "en tant qu'administrateur.")
    for i, iface in enumerate(interfaces):
        print(f"{i}. name = \"{iface.get('name')}\"  |  description = {iface.get('description')}")

    print("\nCopie la valeur 'name' correspondant à ta carte Wi-Fi/Ethernet active "
          "et utilise-la dans la commande cicflowmeter -i \"<name>\" ...")
