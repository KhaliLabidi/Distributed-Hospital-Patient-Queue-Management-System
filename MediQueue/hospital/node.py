
import socket
import threading
import json
import sys

from config import HOSPITALS
from hospital.state import HospitalState
from domain.patient import Patient

def traiter_client(client_socket, client_address, hospital):

    print(f"Client connecté : {client_address}")

    try:
        # Recevoir les données envoyées par le client
        data = b""

        while b"\n" not in data:
            morceau = client_socket.recv(4096)

            if not morceau:
                return

            data += morceau

        # Décoder le message JSON
        message = json.loads(data.split(b"\n", 1)[0].decode("utf-8"))

        action = message.get("action")

        # Traiter la commande demandée
        if action == "PING":

            response = {
                "success": True,
                "message": f"{hospital.name} is alive"
            }
        
        
        elif action == "REGISTER_PATIENT":

            patient_data = message.get("patient", {})

            patient = Patient(
                patient_id=patient_data["patient_id"],
                name=patient_data["name"],
                age=patient_data["age"],
                priority=patient_data["priority"]
            )

            response = hospital.register_patient(patient)
            
        
        elif action == "GET_PATIENTS":

            response = {
                "success": True,
                "patients": hospital.get_patients()
            }



        elif action == "GET_STATUS":

            response = {
                "success": True,
                "data": hospital.get_status()
            }
            
        elif action == "ALLOCATE_NEXT_PATIENT":

            response = hospital.assign_next_patient()
            
        elif action == "COMPLETE_CONSULTATION":
            patient_id = message.get("patient_id")
            response = hospital.complete_consultation(patient_id)

        else:

            response = {
                "success": False,
                "error": "Unknown action"
            }

        # Envoyer la réponse au client
        response_json = json.dumps(response) + "\n"

        client_socket.sendall(response_json.encode("utf-8"))

    except json.JSONDecodeError:

        response = {
            "success": False,
            "error": "Invalid JSON message"
        }

        client_socket.sendall(
            (json.dumps(response) + "\n").encode("utf-8")
        )

    except Exception as e:

        print(f"Erreur client : {e}")

    finally:

        client_socket.close()
        print(f"Connexion fermée : {client_address}")


def lancer_hopital(hospital_id):

    if hospital_id not in HOSPITALS:
        print("Identifiant d'hôpital inconnu.")
        return

    config = HOSPITALS[hospital_id]

    hospital = HospitalState(
        hospital_id=hospital_id,
        name=config["name"],
        doctors=config["doctors"],
        rooms=config["rooms"]
    )

    # Création du serveur TCP
    serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    serveur.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    serveur.bind((config["host"], config["port"]))

    serveur.listen(5)

    print(f"{hospital.name} démarré.")
    print(f"Adresse : {config['host']}:{config['port']}")
    print("En attente des connexions...")

    try:

        while True:

            client_socket, client_address = serveur.accept()

            # Un thread pour chaque client
            thread = threading.Thread(
                target=traiter_client,
                args=(client_socket, client_address, hospital)
            )

            thread.start()

    except KeyboardInterrupt:

        print("\nArrêt du serveur...")

    finally:

        serveur.close()


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage : python -m hospital.node HOSPITAL_A")
    else:
        lancer_hopital(sys.argv[1])
