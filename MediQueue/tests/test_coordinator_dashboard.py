from coordinator.client import send_coordinator_request

response = send_coordinator_request({
    "action": "GET_ALL_HOSPITALS_DATA"
})

print("DASHBOARD DATA:")
print(response)