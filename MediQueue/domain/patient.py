
from datetime import datetime


class Patient:

    def __init__(self, patient_id, name, age, priority):

        self.patient_id = patient_id
        self.name = name
        self.age = age
        self.priority = priority

        self.registration_time = datetime.now().isoformat()

        self.status = "WAITING"

        # Ressources affectées
        self.doctor_id = None
        self.room_id = None

    def to_dict(self):

        return {
            "patient_id": self.patient_id,
            "name": self.name,
            "age": self.age,
            "priority": self.priority,
            "registration_time": self.registration_time,
            "status": self.status,
            "doctor_id": self.doctor_id,
            "room_id": self.room_id
        }
