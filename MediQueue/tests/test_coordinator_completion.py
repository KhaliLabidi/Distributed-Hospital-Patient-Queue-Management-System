
from coordinator.client import (
    send_coordinator_request,
    send_hospital_request
)

patient_id = "P401"

# TEST 1 - Complete consultation
print("TEST 1 - COMPLETE CONSULTATION")

response = send_coordinator_request({
    "action": "COMPLETE_CONSULTATION",
    "patient_id": patient_id
})

print(response)

# TEST 2 - Verify patient status
print("\nTEST 2 - VERIFY PATIENT STATUS")

hospital_id = response.get("hospital_id")

if response.get("success") and hospital_id:

    patients_result = send_hospital_request(
        hospital_id,
        {"action": "GET_PATIENTS"}
    )

    patient = next(
        (
            p for p in patients_result.get("patients", [])
            if p.get("patient_id") == patient_id
        ),
        None
    )

    print(patient)

    # TEST 3 - Verify resources
    print("\nTEST 3 - VERIFY HOSPITAL RESOURCES")

    status_result = send_hospital_request(
        hospital_id,
        {"action": "GET_STATUS"}
    )

    print(status_result)

else:
    print("Completion failed:", response)
