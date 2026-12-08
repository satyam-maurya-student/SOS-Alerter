from flask import Flask, request, jsonify, render_template_string
from datetime import datetime

app = Flask(__name__)
alerts = []
police_replies = []
sent_history = []

HTML_DASHBOARD = """
<!DOCTYPE html>
<html>
<head>
    <title>Police Control Room - Live SOS Receiver</title>
    <style>
        body { font-family: Arial, sans-serif; background: #0f172a; color: #f8fafc; padding: 20px; }
        .header { background: #1e293b; padding: 15px 20px; border-left: 6px solid #3b82f6; margin-bottom: 20px; }
        .alert-card { background: #450a0a; border: 2px solid #ef4444; padding: 15px; border-radius: 8px; margin-bottom: 15px; }
        .badge { background: #ef4444; color: white; padding: 4px 10px; border-radius: 4px; font-weight: bold; }
        .chat-box { background: #1e293b; padding: 15px; border-radius: 8px; margin-top: 20px; }
        input[type=text] { width: 75%; padding: 10px; border-radius: 4px; border: none; font-size: 14px; }
        button { padding: 10px 20px; background: #22c55e; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold; font-size: 14px; }
        button:hover { background: #16a34a; }
    </style>
</head>
<body>
    <div class="header">
        <h2>🚓 S.K. PURI POLICE STATION — LIVE SOS RECEIVER</h2>
        <p>Status: <b style="color:#22c55e;">ONLINE</b> | Fixed-Pole Zero-GPS Emergency Network</p>
    </div>

    <div id="alerts-container">
        <p style="color: #94a3b8;">No active emergencies. Monitoring fixed poles...</p>
    </div>

    <div class="chat-box">
        <h3>🎙️ Two-Way Intercom to Street Pole (Transmit Voice to Victim)</h3>
        <form id="voice-form" onsubmit="transmitVoice(event)">
            <input type="text" id="reply-input" placeholder="Type instructions for the victim (spoken aloud at the pole)..." required autocomplete="off">
            <button type="submit">Transmit Voice</button>
        </form>
        <ul id="history-list" style="margin-top: 15px;"></ul>
    </div>

    <script>
        async function fetchUpdates() {
            try {
                const res = await fetch('/api/status');
                const data = await res.json();

                const container = document.getElementById('alerts-container');
                if (data.alerts.length === 0) {
                    container.innerHTML = '<p style="color: #94a3b8;">No active emergencies. Monitoring fixed poles...</p>';
                } else {
                    container.innerHTML = data.alerts.slice().reverse().map(a => `
                        <div class="alert-card">
                            <span class="badge">${a.intensity}</span> &nbsp; <b>Time:</b> ${a.time}<br><br>
                            <b>Pole ID:</b> ${a.pole_id}<br>
                            <b>Fixed Location:</b> ${a.location}<br>
                            <b>AI Summary:</b> ${a.summary}<br>
                            <b>Victim Raw Audio:</b> <i>"${a.transcript}"</i>
                        </div>
                    `).join('');
                }

                const historyList = document.getElementById('history-list');
                historyList.innerHTML = data.history.map(r => `<li><b>[Officer Dispatched Voice]:</b> ${r}</li>`).join('');
            } catch (e) {}
        }

        async function transmitVoice(event) {
            event.preventDefault();
            const input = document.getElementById('reply-input');
            const msg = input.value.trim();
            if (!msg) return;

            input.value = '';
            await fetch('/send_reply', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ reply: msg })
            });
            fetchUpdates();
        }

        setInterval(fetchUpdates, 2000);
        fetchUpdates();
    </script>
</body>
</html>
"""

@app.route("/")
def dashboard():
    return render_template_string(HTML_DASHBOARD)

@app.route("/api/status")
def api_status():
    return jsonify({"alerts": alerts, "history": sent_history})

@app.route("/sos_signal", methods=["POST"])
def receive_sos():
    data = request.json
    data["time"] = datetime.now().strftime("%H:%M:%S")
    alerts.append(data)
    print(f"\n🚨 [ALERT RECEIVED] Pole: {data['pole_id']} | Intensity: {data['intensity']}")
    return jsonify({"status": "RECEIVED"})

@app.route("/send_reply", methods=["POST"])
def send_reply():
    data = request.get_json(silent=True) or {}
    msg = data.get("reply") or request.form.get("reply")
    if msg:
        police_replies.append(msg)
        sent_history.append(msg)
        print(f"🎙️ [OFFICER TRANSMITTED]: {msg}")
    return jsonify({"status": "QUEUED"})

@app.route("/get_police_voice", methods=["GET"])
def get_police_voice():
    if police_replies:
        return jsonify({"message": police_replies.pop(0)})
    return jsonify({"message": ""})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)