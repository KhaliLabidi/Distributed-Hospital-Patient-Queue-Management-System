
import socket
import json


def send_request(port, message):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    client.connect(("127.0.0.1", port))

    client.sendall(
        (json.dumps(message) + "\n").encode("utf-8")
    )

    data = b""

    while b"\n" not in data:
        chunk = client.recv(4096)

        if not chunk:
            break

        data += chunk

    client.close()

    return json.loads(data.decode("utf-8"))


# Enregistrer un patient dans l'hôpital A
patient = {
    "patient_id": "P001",
    "name": "Patient Test",
    "age": 35,
    "priority": 2
}

request = {
    "action": "REGISTER_PATIENT",
    "patient": patient
}

print("TEST REGISTER_PATIENT")
print(send_request(6101, request))


# Vérifier la file d'attente
print("\nTEST GET_PATIENTS")

print(send_request(6101, {
    "action": "GET_PATIENTS"
}))


# Vérifier les statistiques
print("\nTEST GET_STATUS")

print(send_request(6101, {
    "action": "GET_STATUS"
}))
