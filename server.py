from flask import Flask, jsonify
import time, os, sys

app = Flask(__name__)

HARGA_PER_JAM = 4000
DURASI = 3600

pcs = {
    "PC01": {"status": "locked", "expire": 0},
    "PC02": {"status": "locked", "expire": 0},
    "PC03": {"status": "locked", "expire": 0},
}
income_today = 0

def get_pc(pc_id):
    global income_today
    pc = pcs.get(pc_id)
    if not pc:
        return {"status": "locked", "remainingSeconds": 0, "incomeToday": income_today}
    now = time.time()
    if pc["status"] == "unlocked" and now >= pc["expire"]:
        pc["status"] = "locked"
        pc["expire"] = 0
        sisa = 0
    elif pc["status"] == "unlocked":
        sisa = int(pc["expire"] - now)
    else:
        sisa = 0
    return {"status": pc["status"], "remainingSeconds": sisa, "incomeToday": income_today}

@app.route('/status/<pc_id>')
def status(pc_id):
    return jsonify(get_pc(pc_id))

@app.route('/buka/<pc_id>')
def buka(pc_id):
    global income_today
    if pc_id in pcs:
        now = time.time()
        if pcs[pc_id]["status"] == "unlocked" and pcs[pc_id]["expire"] > now:
            pcs[pc_id]["expire"] += DURASI
        else:
            pcs[pc_id]["status"] = "unlocked"
            pcs[pc_id]["expire"] = now + DURASI
        income_today += HARGA_PER_JAM
    return jsonify(get_pc(pc_id))

@app.route('/kunci/<pc_id>')
def kunci(pc_id):
    if pc_id in pcs:
        pcs[pc_id]["status"] = "locked"
        pcs[pc_id]["expire"] = 0
    return jsonify(get_pc(pc_id))

def get_dashboard_path():
    # Kalau jalan sebagai EXE, file ada di folder sementara PyInstaller
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, 'dashboard.html')
    return os.path.join(os.path.dirname(__file__), 'dashboard.html')

@app.route('/')
def dashboard():
    with open(get_dashboard_path(), encoding='utf-8') as f:
        return f.read()

if __name__ == '__main__':
    print("Server jalan di http://localhost:5000")
    print("Buka di Chrome: http://localhost:5000")
    # Biar gak ke-close kalau double-click
    app.run(host='0.0.0.0', port=5000)
