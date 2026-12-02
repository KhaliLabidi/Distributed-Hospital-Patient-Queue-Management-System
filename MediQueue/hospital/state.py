
import threading


class HospitalState:

    def __init__(self, hospital_id, name, doctors, rooms):

        self.hospital_id = hospital_id
        self.name = name

        self.total_doctors = doctors
        self.total_rooms = rooms

        self.available_doctors = doctors
        self.available_rooms = rooms

        self.total_patients = 0
        self.waiting_patients = 0

        # File d'attente locale
        self.patients = []
        # Identifiants des ressources disponibles
        self.available_doctor_ids = [
            f"D{i}" for i in range(1, doctors + 1)
        ]

        self.available_room_ids = [
            f"R{i}" for i in range(1, rooms + 1)
        ]

        # Protection des données partagées
        self.lock = threading.Lock()

    def register_patient(self, patient):

        with self.lock:

            # Vérifier si le patient existe déjà
            for p in self.patients:

                if p.patient_id == patient.patient_id:

                    return {
                        "success": False,
                        "error": "Patient already registered"
                    }

            # Vérifier la priorité
            if patient.priority not in [1, 2, 3, 4, 5]:

                return {
                    "success": False,
                    "error": "Priority must be between 1 and 5"
                }

            # Ajouter et trier les patients
            self.patients.append(patient)

            self.patients.sort(
                key=lambda p: p.priority
            )

            self.total_patients += 1
            self.waiting_patients += 1

            return {
                "success": True,
                "message": "Patient registered successfully",
                "patient": patient.to_dict()
            }

    def get_status(self):

        with self.lock:

            return {
                "hospital_id": self.hospital_id,
                "name": self.name,
                "total_doctors": self.total_doctors,
                "available_doctors": self.available_doctors,
                "total_rooms": self.total_rooms,
                "available_rooms": self.available_rooms,
                "total_patients": self.total_patients,
                "waiting_patients": self.waiting_patients
            }

    def get_patients(self):

        with self.lock:

            return [
                patient.to_dict()
                for patient in self.patients
            ]
            
    
    def assign_next_patient(self):

        with self.lock:

            # Vérifier les ressources disponibles
            if not self.available_doctor_ids:
                return {
                    "success": False,
                    "error": "No available doctor"
                }

            if not self.available_room_ids:
                return {
                    "success": False,
                    "error": "No available room"
                }

            # Chercher le premier patient en attente
            patient = None

            for p in self.patients:

                if p.status == "WAITING":
                    patient = p
                    break

            if patient is None:
                return {
                    "success": False,
                    "error": "No waiting patients"
                }

            # Affecter les ressources
            doctor_id = self.available_doctor_ids.pop(0)
            room_id = self.available_room_ids.pop(0)

            patient.doctor_id = doctor_id
            patient.room_id = room_id
            patient.status = "IN_CONSULTATION"

            # Mettre à jour les compteurs
            self.available_doctors = len(self.available_doctor_ids)
            self.available_rooms = len(self.available_room_ids)

            self.waiting_patients -= 1

            return {
                "success": True,
                "message": "Patient assigned successfully",
                "patient": patient.to_dict()
            }


    def complete_consultation(self, patient_id):

        with self.lock:

            # Rechercher le patient
            patient = None

            for p in self.patients:
                if p.patient_id == patient_id:
                    patient = p
                    break

            if patient is None:
                return {
                    "success": False,
                    "error": "Patient not found"
                }

            # Vérifier que le patient est en consultation
            if patient.status != "IN_CONSULTATION":
                return {
                    "success": False,
                    "error": "Patient is not in consultation"
                }

            # Libérer le médecin
            self.available_doctor_ids.append(patient.doctor_id)

            # Libérer la salle
            self.available_room_ids.append(patient.room_id)

            # Trier les ressources pour garder un ordre stable
            self.available_doctor_ids.sort()
            self.available_room_ids.sort()

            # Mettre à jour le patient
            patient.status = "COMPLETED"

            # Mettre à jour les compteurs
            self.available_doctors = len(self.available_doctor_ids)
            self.available_rooms = len(self.available_room_ids)

            return {
                "success": True,
                "message": "Consultation completed successfully",
                "patient": patient.to_dict()
            }

