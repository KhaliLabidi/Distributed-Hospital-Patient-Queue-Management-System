
import socket
import json

HOST = "127.0.0.1"
PORT = 6101


def envoyer_requete(action):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    client.connect((HOST, PORT))

    message = {
        "action": action
    }

    # Envoyer la requête JSON
    client.sendall(
        (json.dumps(message) + "\n").encode("utf-8")
    )

    # Recevoir la réponse
    data = b""

    while b"\n" not in data:
        morceau = client.recv(4096)

        if not morceau:
            break

        data += morceau

    client.close()

    if data:
        return json.loads(data.decode("utf-8"))

    return None


# Test 1 : vérifier que l'hôpital fonctionne
print("TEST PING")
print(envoyer_requete("PING"))

# Test 2 : récupérer l'état de l'hôpital
print("\nTEST GET_STATUS")
print(envoyer_requete("GET_STATUS"))
