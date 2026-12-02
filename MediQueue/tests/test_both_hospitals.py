
import socket
import json
from concurrent.futures import ThreadPoolExecutor


def get_hospital_status(hospital_name, port):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    client.connect(("127.0.0.1", port))

    message = {"action": "GET_STATUS"}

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

    response = json.loads(data.decode("utf-8"))

    print(f"\n--- {hospital_name} ---")
    print(response)

    return response


# Envoyer des requêtes aux deux hôpitaux simultanément
with ThreadPoolExecutor(max_workers=2) as executor:

    future_a = executor.submit(
        get_hospital_status, "Hospital A", 6101
    )

    future_b = executor.submit(
        get_hospital_status, "Hospital B", 6102
    )

    result_a = future_a.result()
    result_b = future_b.result()


# Vérification
assert result_a["success"] is True
assert result_b["success"] is True

assert result_a["data"]["hospital_id"] == "HOSPITAL_A"
assert result_b["data"]["hospital_id"] == "HOSPITAL_B"

print("\nSUCCESS: Both hospitals are responding independently!")
