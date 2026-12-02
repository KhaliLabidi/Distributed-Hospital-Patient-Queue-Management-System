
import socket
import json
from config import HOST, COORDINATOR_PORT
from config import HOSPITALS


def send_hospital_request(hospital_id, message):

    # Vérifier l'identifiant de l'hôpital
    if hospital_id not in HOSPITALS:
        return {
            "success": False,
            "error": "Unknown hospital"
        }

    hospital = HOSPITALS[hospital_id]

    try:
        # Établir la connexion TCP
        client = socket.create_connection(
            (hospital["host"], hospital["port"]),
            timeout=5
        )

        # Envoyer le message JSON
        request = json.dumps(message) + "\n"
        client.sendall(request.encode("utf-8"))

        # Recevoir la réponse
        data = b""

        while b"\n" not in data:
            chunk = client.recv(4096)

            if not chunk:
                break

            data += chunk

        client.close()

        if not data:
            return {
                "success": False,
                "error": "Empty response from hospital"
            }

        response = json.loads(
            data.decode("utf-8").split("\n", 1)[0]
        )

        return response

    except (socket.timeout, OSError) as e:
        return {
            "success": False,
            "error": f"Hospital communication error: {e}"
        }

    except json.JSONDecodeError:
        return {
            "success": False,
            "error": "Invalid JSON response from hospital"
        }
        

def send_coordinator_request(message):

    try:
        # Établir une connexion TCP avec le Coordinator
        client = socket.create_connection(
            (HOST, COORDINATOR_PORT),
            timeout=5
        )

        # Envoyer le message JSON
        request = json.dumps(message) + "\n"
        client.sendall(request.encode("utf-8"))

        # Recevoir la réponse
        data = b""

        while b"\n" not in data:
            chunk = client.recv(4096)

            if not chunk:
                break

            data += chunk

        client.close()

        if not data:
            return {
                "success": False,
                "error": "Empty response from Coordinator"
            }

        response = json.loads(
            data.decode("utf-8").split("\n", 1)[0]
        )

        return response

    except (socket.timeout, OSError) as e:
        return {
            "success": False,
            "error": f"Coordinator communication error: {e}"
        }

    except json.JSONDecodeError:
        return {
            "success": False,
            "error": "Invalid JSON response from Coordinator"
        }

