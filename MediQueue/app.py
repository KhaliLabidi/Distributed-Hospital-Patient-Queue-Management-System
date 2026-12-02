
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from config import FLASK_HOST, FLASK_PORT
from coordinator.client import send_coordinator_request


app = Flask(__name__)

# Clé utilisée pour les messages Flash
app.secret_key = "mediqueue-development-key"


# --------------------------------------------------
# Récupération des données du dashboard
# --------------------------------------------------

def get_dashboard_data():

    response = send_coordinator_request({
        "action": "GET_ALL_HOSPITALS_DATA"
    })

    if not response.get("success"):
        return [], "Coordinator unavailable"

    hospitals = []

    for hospital_id, result in response.get(
        "hospitals", {}
    ).items():

        if result.get("success"):

            data = result.get("data", {})
            patients = result.get("patients", [])

            hospitals.append({
                "hospital_id": hospital_id,
                "name": data.get("name", hospital_id),
                "available": True,
                "total_doctors": data.get("total_doctors", 0),
                "available_doctors": data.get(
                    "available_doctors", 0
                ),
                "total_rooms": data.get("total_rooms", 0),
                "available_rooms": data.get(
                    "available_rooms", 0
                ),
                "total_patients": data.get(
                    "total_patients", 0
                ),
                "waiting_patients": data.get(
                    "waiting_patients", 0
                ),
                "patients": patients
            })

        else:

            hospitals.append({
                "hospital_id": hospital_id,
                "name": hospital_id,
                "available": False,
                "error": result.get("error"),
                "patients": []
            })

    return hospitals, None


# --------------------------------------------------
# Page principale : Dashboard
# --------------------------------------------------

@app.route("/")
def index():

    hospitals, error = get_dashboard_data()

    total_waiting = sum(
        h.get("waiting_patients", 0)
        for h in hospitals
    )

    total_consultation = sum(
        sum(
            1 for p in h.get("patients", [])
            if p.get("status") == "IN_CONSULTATION"
        )
        for h in hospitals
    )

    total_completed = sum(
        sum(
            1 for p in h.get("patients", [])
            if p.get("status") == "COMPLETED"
        )
        for h in hospitals
    )

    return render_template(
        "index.html",
        hospitals=hospitals,
        error=error,
        total_waiting=total_waiting,
        total_consultation=total_consultation,
        total_completed=total_completed
    )


# --------------------------------------------------
# Enregistrement d'un patient
# --------------------------------------------------

@app.route("/register", methods=["POST"])
def register_patient():

    patient_id = request.form.get(
        "patient_id", ""
    ).strip()

    name = request.form.get(
        "name", ""
    ).strip()

    age = request.form.get("age", "")
    priority = request.form.get("priority", "")

    # Validation des informations
    if not patient_id or not name or not age or not priority:

        flash("Tous les champs sont obligatoires.", "error")
        return redirect(url_for("index"))

    try:
        age = int(age)
        priority = int(priority)

    except ValueError:

        flash("Age et priorité doivent être numériques.", "error")
        return redirect(url_for("index"))

    if age <= 0 or not 1 <= priority <= 5:

        flash("Age invalide ou priorité incorrecte.", "error")
        return redirect(url_for("index"))

    # Envoyer la demande au Coordinator
    response = send_coordinator_request({
        "action": "REGISTER_PATIENT",
        "patient_id": patient_id,
        "name": name,
        "age": age,
        "priority": priority
    })

    if response.get("success"):

        hospital_id = response.get(
            "hospital_id", "Unknown"
        )

        flash(
            f"Patient enregistré avec succès dans {hospital_id}.",
            "success"
        )

    else:

        flash(
            response.get("error", "Registration failed."),
            "error"
        )

    return redirect(url_for("index"))


# --------------------------------------------------
# Allocation du prochain patient
# --------------------------------------------------

@app.route("/allocate", methods=["POST"])
def allocate_patient():

    response = send_coordinator_request({
        "action": "ALLOCATE_NEXT_PATIENT"
    })

    if response.get("success"):

        patient = response.get("patient", {})

        flash(
            f"Patient {patient.get('patient_id')} affecté "
            f"à {response.get('hospital_id')}.",
            "success"
        )

    else:

        flash(
            response.get(
                "error",
                "Allocation impossible."
            ),
            "error"
        )

    return redirect(url_for("index"))


# --------------------------------------------------
# Terminer une consultation
# --------------------------------------------------

@app.route("/complete", methods=["POST"])
def complete_consultation():

    patient_id = request.form.get(
        "patient_id", ""
    ).strip()

    if not patient_id:

        flash("Patient ID is required.", "error")
        return redirect(url_for("index"))

    response = send_coordinator_request({
        "action": "COMPLETE_CONSULTATION",
        "patient_id": patient_id
    })

    if response.get("success"):

        flash(
            f"Consultation du patient {patient_id} terminée.",
            "success"
        )

    else:

        flash(
            response.get(
                "error",
                "Completion failed."
            ),
            "error"
        )

    return redirect(url_for("index"))


# --------------------------------------------------
# Démarrage de Flask
# --------------------------------------------------

if __name__ == "__main__":

    print("MediQueue Web Application démarrée.")
    print(f"http://{FLASK_HOST}:{FLASK_PORT}")

    app.run(
        host=FLASK_HOST,
        port=FLASK_PORT,
        debug=False
    )
