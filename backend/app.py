from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Store alerts
alerts = []

NLP_API_URL = "http://127.0.0.1:5001/analyze"

# ---------------- ALERTS API ----------------
@app.route("/alerts", methods=["GET"])
def get_alerts():
    return jsonify(alerts[::-1])  # latest first


# ---------------- SEND MESSAGE ----------------
@app.route("/send-message", methods=["POST"])
def send_message():
    data = request.get_json()
    message = data.get("message", "")

    response = requests.post(
        NLP_API_URL,
        json={"message": message}
    )

    result = response.json()
    risk = result["risk"]

    if risk == "safe":
        action = "allowed"
    elif risk == "bullying":
        action = "warning_sent"
    else:
        action = "blocked_and_parent_alerted"

    alert = {
        "message": message,
        "risk": risk,
        "action": action,
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    if risk != "safe":
        alerts.append(alert)

    return jsonify(alert)


# ---------------- PARENT DASHBOARD ----------------
@app.route("/parent-dashboard", methods=["GET"])
def parent_dashboard():
    return jsonify({
        "screenTimeToday": 265,
        "averageDailyTime": 230,
        "alertsToday": len(alerts),
        "appsUsage": [
            {"app": "YouTube", "minutes": 130, "category": "Entertainment"},
            {"app": "WhatsApp", "minutes": 65, "category": "Social"},
            {"app": "Instagram", "minutes": 45, "category": "Social"},
            {"app": "Games", "minutes": 25, "category": "Games"}
        ],
        "topContacts": [
            {"name": "Friend A", "messages": 120},
            {"name": "Friend B", "messages": 85},
            {"name": "Unknown", "messages": 15}
        ]
    })

parent_controls = {
    "blocked_apps": [],
    "mute_notifications": False,
    "explanation_requested": False
}

@app.route("/parent-control", methods=["POST"])
def parent_control():
    data = request.get_json()
    action = data.get("action")
    value = data.get("value")

    if action == "block_app":
        parent_controls["blocked_apps"].append({
            "app": value,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    elif action == "mute_notifications":
        parent_controls["mute_notifications"] = value

    elif action == "request_explanation":
        parent_controls["explanation_requested"] = True

    return jsonify({
        "status": "success",
        "controls": parent_controls
    })


@app.route("/parent-control-status", methods=["GET"])
def parent_control_status():
    return jsonify(parent_controls)
@app.route("/language-safety", methods=["POST"])
def language_safety():
    data = request.get_json()
    message = data.get("text", "")

    response = requests.post(
        NLP_API_URL,
        json={"message": message}
    )

    result = response.json()
    risk = result["risk"]

    return jsonify({
        "risk": "Unsafe Language" if risk != "safe" else "Safe",
        "severity": "High" if risk != "safe" else "Low",
        "action": "Blocked & Parent Alerted" if risk != "safe" else "Allowed"
    })
# ---------------- MATURE CONTENT FILTER ----------------
@app.route("/mature-filter", methods=["POST"])
def mature_filter():
    data = request.get_json()
    text = data.get("text", "")

    response = requests.post(
        NLP_API_URL,
        json={"message": text}
    )

    result = response.json()
    risk = result["risk"]

    if risk in ["sexual", "adult", "nsfw"]:
        action = "blocked_and_parent_alerted"

        alert = {
            "message": text,
            "risk": "mature_content",
            "action": action,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        alerts.append(alert)

        return jsonify({
            "allowed": False,
            "risk": "Mature Content",
            "action": action
        })

    return jsonify({
        "allowed": True,
        "risk": "Safe",
        "action": "allowed"
    })

# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(port=5000, debug=True)
