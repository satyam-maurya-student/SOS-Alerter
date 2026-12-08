from flask import Flask, request, jsonify, render_template
from datetime import datetime

app = Flask(__name__)
alerts = []
chat_log = []
police_voice_queue = []

@app.route("/")
def dashboard():
    return render_template("index.html")

@app.route("/api/status")
def api_status():
    return jsonify({"alerts": alerts, "chat": chat_log})

@app.route("/sos_signal", methods=["POST"])
def receive_sos():
    data = request.json
    now = datetime.now().strftime("%H:%M:%S")
    data["time"] = now
    alerts.append(data)
    chat_log.append({
        "sender": "VICTIM",
        "text": data.get("transcript", ""),
        "time": now
    })
    print(f"\n🚨 [ALERT RECEIVED] Pole: {data['pole_id']} | Intensity: {data['intensity']}")
    return jsonify({"status": "RECEIVED"})

@app.route("/send_reply", methods=["POST"])
def send_reply():
    data = request.get_json(silent=True) or {}
    msg = data.get("reply")
    if msg:
        now = datetime.now().strftime("%H:%M:%S")
        police_voice_queue.append(msg)
        chat_log.append({
            "sender": "POLICE",
            "text": msg,
            "time": now
        })
        print(f"🎙️ [OFFICER TRANSMITTED]: {msg}")
    return jsonify({"status": "QUEUED"})

@app.route("/get_police_voice", methods=["GET"])
def get_police_voice():
    if police_voice_queue:
        return jsonify({"message": police_voice_queue.pop(0)})
    return jsonify({"message": ""})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)