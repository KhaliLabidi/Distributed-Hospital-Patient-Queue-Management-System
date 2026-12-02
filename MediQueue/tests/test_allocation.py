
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

    if not data:
        raise RuntimeError("Empty server response")

    return json.loads(data.decode("utf-8"))


# Ajouter trois patients
patients = [
    {
        "patient_id": "P201",
        "name": "Ahmed",
        "age": 30,
        "priority": 3
    },
    {
        "patient_id": "P202",
        "name": "Sami",
        "age": 45,
        "priority": 1
    },
    {
        "patient_id": "P203",
        "name": "Ali",
        "age": 25,
        "priority": 2
    }
]

for patient in patients:

    response = send_request(6101, {
        "action": "REGISTER_PATIENT",
        "patient": patient
    })

    print("Registration:", response)


# Affecter deux patients
for i in range(2):

    response = send_request(6101, {
        "action": "ALLOCATE_NEXT_PATIENT"
    })

    print("\nAllocation:", response)


# Vérifier l'état de l'hôpital
print("\n--- HOSPITAL STATUS ---")

print(send_request(6101, {
    "action": "GET_STATUS"
}))

# Vérifier les patients
print("\n--- PATIENTS ---")

print(send_request(6101, {
    "action": "GET_PATIENTS"
}))
