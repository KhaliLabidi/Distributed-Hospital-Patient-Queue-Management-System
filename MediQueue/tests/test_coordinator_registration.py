
from coordinator.client import send_hospital_request

print("HOSPITAL A PATIENTS:")
result = send_hospital_request(
    "HOSPITAL_A",
    {"action": "GET_PATIENTS"}
)
print(result)

print("\nHOSPITAL B PATIENTS:")
result = send_hospital_request(
    "HOSPITAL_B",
    {"action": "GET_PATIENTS"}
)
print(result)
