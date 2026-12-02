
import socket
import json


def send_request(message):

    client = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    client.connect(("127.0.0.1", 6000))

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

    return json.loads(
        data.decode("utf-8").split("\n", 1)[0]
    )


# Test 1 : Coordinator PING
print("TEST 1 - PING")

response = send_request({
    "action": "PING"
})

print(response)


# Test 2 : Get Hospital A status
print("\nTEST 2 - HOSPITAL A")

response = send_request({
    "action": "GET_HOSPITAL_STATUS",
    "hospital_id": "HOSPITAL_A"
})

print(response)


# Test 3 : Get all hospitals status
print("\nTEST 3 - ALL HOSPITALS")

response = send_request({
    "action": "GET_ALL_HOSPITALS_STATUS"
})

print(response)
