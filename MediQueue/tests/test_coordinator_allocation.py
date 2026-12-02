
from coordinator.client import (
    send_coordinator_request,
    send_hospital_request
)

# Step 1: Request patient allocation
print("TEST 1 - ALLOCATE NEXT PATIENT")

response = send_coordinator_request({
    "action": "ALLOCATE_NEXT_PATIENT"
})

print(response)

# Step 2: Verify the selected hospital
if response.get("success"):

    hospital_id = response["hospital_id"]

    print("\nTEST 2 - VERIFY HOSPITAL")
    print("Selected hospital:", hospital_id)

    # Retrieve patients from the selected hospital
    result = send_hospital_request(
        hospital_id,
        {"action": "GET_PATIENTS"}
    )

    print("\nTEST 3 - VERIFY PATIENT STATUS")
    print(result)

    # Display hospital status
    status = send_hospital_request(
        hospital_id,
        {"action": "GET_STATUS"}
    )

    print("\nTEST 4 - VERIFY RESOURCES")
    print(status)

else:
    print("\nAllocation was not possible.")
