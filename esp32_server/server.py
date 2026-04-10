from flask import Flask, request, jsonify, render_template
import time
import json
import os

app = Flask(__name__)

DATA_FILE = "devices.json"

# โหลดข้อมูลเก่า
if os.path.exists(DATA_FILE):
    with open(DATA_FILE, "r") as f:
        try:
            devices = json.load(f)
        except:
            devices = {}
else:
    devices = {}

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/data", methods=["POST"])
def receive_data():

    data = request.json
    device_id = data.get("id")

    if not device_id:
        return jsonify({"error": "no id"}), 400

    devices[device_id] = {
        "last_seen": time.time(),
        "data": data
    }

    with open(DATA_FILE, "w") as f:
        json.dump(devices, f)

    return jsonify({"status": "ok"})


@app.route("/api/devices")
def device_list():

    now = time.time()
    result = {}

    for dev_id, dev in devices.items():

        last = dev["last_seen"]

        status = "ONLINE"
        if now - last > 15:
            status = "OFFLINE"

        result[dev_id] = {
            "status": status,
            "last_seen": int(last),
            "data": dev["data"]
        }

    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)