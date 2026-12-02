
from hospital.state import HospitalState

hospital = HospitalState(
    hospital_id="HOSPITAL_A",
    name="Hôpital A",
    doctors=4,
    rooms=6
)

print(hospital.get_status())
