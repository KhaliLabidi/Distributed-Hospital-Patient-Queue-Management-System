
from coordinator.client import send_hospital_request


# Tester Hospital A
response_a = send_hospital_request(
    "HOSPITAL_A",
    {"action": "GET_STATUS"}
)

print("Hospital A:")
print(response_a)


# Tester Hospital B
response_b = send_hospital_request(
    "HOSPITAL_B",
    {"action": "GET_STATUS"}
)

print("\nHospital B:")
print(response_b)
