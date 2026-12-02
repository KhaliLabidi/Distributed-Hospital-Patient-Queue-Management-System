
import socket
import threading
import json

from config import HOST, COORDINATOR_PORT, HOSPITALS
from coordinator.client import send_hospital_request


def choisir_hopital():

    meilleur_hopital = None
    minimum_patients = float("inf")

    # Parcourir tous les hôpitaux
    for hospital_id in HOSPITALS:

        # Récupérer l'état actuel de l'hôpital
        result = send_hospital_request(
            hospital_id,
            {"action": "GET_STATUS"}
        )

        # Vérifier la réponse
        if not result.get("success"):
            continue

        status = result.get("data", {})

        # Vérifier les ressources disponibles
        if status.get("available_doctors", 0) <= 0:
            continue

        if status.get("available_rooms", 0) <= 0:
            continue

        # Récupérer le nombre de patients en attente
        waiting = status.get("waiting_patients", 0)

        # Choisir l'hôpital ayant le moins de patients en attente
        if waiting < minimum_patients:

            minimum_patients = waiting
            meilleur_hopital = hospital_id

    return meilleur_hopital


def choisir_hopital_pour_allocation():

    meilleur_hopital = None
    meilleure_priorite = float("inf")
    minimum_patients = float("inf")

    # Parcourir tous les hôpitaux
    for hospital_id in HOSPITALS:

        # Vérifier les ressources disponibles
        status_result = send_hospital_request(
            hospital_id,
            {"action": "GET_STATUS"}
        )

        if not status_result.get("success"):
            continue

        status = status_result.get("data", {})

        if status.get("available_doctors", 0) <= 0:
            continue

        if status.get("available_rooms", 0) <= 0:
            continue

        # Récupérer les patients de l'hôpital
        patients_result = send_hospital_request(
            hospital_id,
            {"action": "GET_PATIENTS"}
        )

        if not patients_result.get("success"):
            continue

        patients = patients_result.get("patients", [])

        # Garder uniquement les patients en attente
        waiting_patients = [
            patient for patient in patients
            if patient.get("status") == "WAITING"
        ]

        if not waiting_patients:
            continue

        # Trouver le patient le plus prioritaire
        patient_prioritaire = min(
            waiting_patients,
            key=lambda patient: patient.get("priority", 5)
        )

        priorite = patient_prioritaire.get("priority", 5)
        nombre_attente = len(waiting_patients)

        # Comparer les hôpitaux
        if (
            priorite < meilleure_priorite
            or (
                priorite == meilleure_priorite
                and nombre_attente < minimum_patients
            )
        ):

            meilleure_priorite = priorite
            minimum_patients = nombre_attente
            meilleur_hopital = hospital_id

    return meilleur_hopital



def trouver_hopital_patient(patient_id):

    # Rechercher le patient dans chaque hôpital
    for hospital_id in HOSPITALS:

        result = send_hospital_request(
            hospital_id,
            {"action": "GET_PATIENTS"}
        )

        if not result.get("success"):
            continue

        patients = result.get("patients", [])

        for patient in patients:

            if patient.get("patient_id") == patient_id:
                return hospital_id

    return None



def traiter_client(client_socket, client_address):

    print(f"Client connecté : {client_address}")

    try:
        data = b""

        while b"\n" not in data:
            chunk = client_socket.recv(4096)

            if not chunk:
                return

            data += chunk

        message = json.loads(
            data.split(b"\n", 1)[0].decode("utf-8")
        )

        action = message.get("action")

        # Vérifier que le Coordinator fonctionne
        if action == "PING":

            response = {
                "success": True,
                "message": "Coordinator is alive"
            }

        # Récupérer les informations d'un hôpital
        elif action == "GET_HOSPITAL_STATUS":

            hospital_id = message.get("hospital_id")

            response = send_hospital_request(
                hospital_id,
                {"action": "GET_STATUS"}
            )

        # Récupérer les informations de tous les hôpitaux
        elif action == "GET_ALL_HOSPITALS_STATUS":

            hospitals_status = {}

            for hospital_id in HOSPITALS:

                result = send_hospital_request(
                    hospital_id,
                    {"action": "GET_STATUS"}
                )

                hospitals_status[hospital_id] = result

            response = {
                "success": True,
                "hospitals": hospitals_status
            }
            
        # Enregistrer un patient dans un hôpital
        elif action == "REGISTER_PATIENT":

            # Choisir le meilleur hôpital
            hospital_id = choisir_hopital()

            # Vérifier si un hôpital est disponible
            if hospital_id is None:

                response = {
                    "success": False,
                    "error": "No hospital available"
                }

            else:

                # Préparer les informations du patient
                patient_data = {
                    "patient_id": message.get("patient_id"),
                    "name": message.get("name"),
                    "age": message.get("age"),
                    "priority": message.get("priority")
                }

                # Envoyer la demande à l'hôpital sélectionné
                result = send_hospital_request(
                    hospital_id,
                    {
                        "action": "REGISTER_PATIENT",
                        "patient": patient_data
                    }
                )

                # Ajouter l'identifiant de l'hôpital à la réponse
                if result.get("success"):
                    result["hospital_id"] = hospital_id

                response = result
                
                
                
        
        # Allouer le prochain patient
        elif action == "ALLOCATE_NEXT_PATIENT":

            # Choisir l'hôpital contenant le patient prioritaire
            hospital_id = choisir_hopital_pour_allocation()

            if hospital_id is None:

                response = {
                    "success": False,
                    "error": "No eligible hospital or no waiting patients"
                }

            else:

                # Demander à l'hôpital d'effectuer l'allocation
                result = send_hospital_request(
                    hospital_id,
                    {"action": "ALLOCATE_NEXT_PATIENT"}
                )

                # Ajouter l'identifiant de l'hôpital
                if result.get("success"):
                    result["hospital_id"] = hospital_id

                response = result

                

        # Terminer une consultation
        elif action == "COMPLETE_CONSULTATION":

            patient_id = message.get("patient_id")

            if not patient_id:

                response = {
                    "success": False,
                    "error": "Patient ID is required"
                }

            else:

                # Identifier l'hôpital du patient
                hospital_id = trouver_hopital_patient(patient_id)

                if hospital_id is None:

                    response = {
                        "success": False,
                        "error": "Patient not found"
                    }

                else:

                    # Transmettre la demande à l'hôpital
                    result = send_hospital_request(
                        hospital_id,
                        {
                            "action": "COMPLETE_CONSULTATION",
                            "patient_id": patient_id
                        }
                    )

                    if result.get("success"):
                        result["hospital_id"] = hospital_id

                    response = result


                # Récupérer les informations complètes des hôpitaux
        elif action == "GET_ALL_HOSPITALS_DATA":

            hospitals_data = {}

            for hospital_id in HOSPITALS:

                # Récupérer le statut
                status_result = send_hospital_request(
                    hospital_id,
                    {"action": "GET_STATUS"}
                )

                # Récupérer les patients
                patients_result = send_hospital_request(
                    hospital_id,
                    {"action": "GET_PATIENTS"}
                )

                if status_result.get("success"):

                    hospitals_data[hospital_id] = {
                        "success": True,
                        "data": status_result.get("data", {}),
                        "patients": patients_result.get(
                            "patients", []
                        ) if patients_result.get("success") else []
                    }

                else:

                    hospitals_data[hospital_id] = {
                        "success": False,
                        "error": status_result.get(
                            "error",
                            "Hospital unavailable"
                        ),
                        "patients": []
                    }

            response = {
                "success": True,
                "hospitals": hospitals_data
            }

        else:

            response = {
                "success": False,
                "error": "Unknown coordinator action"
            }

        response_json = json.dumps(response) + "\n"

        client_socket.sendall(
            response_json.encode("utf-8")
        )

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

        response = {
            "success": False,
            "error": str(e)
        }

        try:
            client_socket.sendall(
                (json.dumps(response) + "\n").encode("utf-8")
            )
        except OSError:
            pass

    finally:

        client_socket.close()
        print(f"Connexion fermée : {client_address}")


def lancer_coordinator():

    serveur = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    serveur.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    serveur.bind((HOST, COORDINATOR_PORT))
    serveur.listen(5)

    print("Central Coordinator démarré.")
    print(f"Adresse : {HOST}:{COORDINATOR_PORT}")
    print("En attente des connexions...")

    try:

        while True:

            client_socket, client_address = serveur.accept()

            thread = threading.Thread(
                target=traiter_client,
                args=(client_socket, client_address)
            )

            thread.start()

    except KeyboardInterrupt:

        print("\nArrêt du Coordinator...")

    finally:

        serveur.close()


if __name__ == "__main__":
    lancer_coordinator()
