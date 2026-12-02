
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


# Patients enregistrés dans cet ordre
patients = [
    {"patient_id": "P101", "name": "Ahmed", "age": 30, "priority": 3},
    {"patient_id": "P102", "name": "Sami", "age": 45, "priority": 1},
    {"patient_id": "P103", "name": "Ali", "age": 25, "priority": 5},
    {"patient_id": "P104", "name": "Yassine", "age": 50, "priority": 2},
    {"patient_id": "P105", "name": "Amine", "age": 35, "priority": 3}
]

# Enregistrer les patients
for patient in patients:

    response = send_request(6101, {
        "action": "REGISTER_PATIENT",
        "patient": patient
    })

    print(response)


# Récupérer la file d'attente
response = send_request(6101, {
    "action": "GET_PATIENTS"
})

print("\n--- PRIORITY QUEUE ---")

for patient in response["patients"]:

    print(
        patient["patient_id"],
        patient["name"],
        "Priority:",
        patient["priority"]
    )
