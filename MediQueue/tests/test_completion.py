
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

    return json.loads(data.decode("utf-8").split("\n", 1)[0])


# 1. Enregistrer un patient
registration = send_request(6101, {
    "action": "REGISTER_PATIENT",
    "patient": {
        "patient_id": "P301",
        "name": "Khaled",
        "age": 35,
        "priority": 2
    }
})

print("Registration:", registration)

if not registration["success"]:
    raise RuntimeError(registration["error"])


# 2. Affecter le patient
allocation = send_request(6101, {
    "action": "ALLOCATE_NEXT_PATIENT"
})

print("\nAllocation:", allocation)

if not allocation["success"]:
    raise RuntimeError(allocation["error"])

patient_id = allocation["patient"]["patient_id"]


# 3. Terminer la consultation
completion = send_request(6101, {
    "action": "COMPLETE_CONSULTATION",
    "patient_id": patient_id
})

print("\nCompletion:", completion)


# 4. Vérifier les ressources
status = send_request(6101, {
    "action": "GET_STATUS"
})

print("\nHospital status:", status)


# 5. Vérifier le patient
patients = send_request(6101, {
    "action": "GET_PATIENTS"
})

print("\nPatients:", patients)
