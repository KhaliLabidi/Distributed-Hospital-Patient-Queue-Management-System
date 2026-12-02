"""Configuration générale de MediQueue."""

HOST = "127.0.0.1"

# Serveur Flask
FLASK_HOST = HOST
FLASK_PORT = 5000

# Serveur central
COORDINATOR_HOST = HOST
COORDINATOR_PORT = 6000

# Serveurs des hôpitaux
HOSPITALS = {
    "HOSPITAL_A": {
        "name": "Hôpital A",
        "host": HOST,
        "port": 6101,
        "doctors": 4,
        "rooms": 6,
    },
    "HOSPITAL_B": {
        "name": "Hôpital B",
        "host": HOST,
        "port": 6102,
        "doctors": 4,
        "rooms": 6,
    },
}
