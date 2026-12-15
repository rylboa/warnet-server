from flask import Flask, jsonify, request
import time, os, sys
app = Flask(__name__)

pcs = {f"PC0{i}": {"status": "locked", "expire": 0} for i in range(1, 4)}
income_today = 0
pesan_list = []  # <-- Baru

def get_pc(pc_id):
    pc = pcs.get(pc_id)
    if not pc: return {"status": "locked", "remainingSeconds": 0, "incomeToday": income_today}
    now = time.time()
    if pc["status"] == "unlocked" and now >= pc["expire"]:
        pc["status"] = "locked"; pc["expire"] = 0; sisa = 0
    elif pc["status"] == "unlocked": sisa = int(pc["expire"] - now)
    else: sisa = 0
    return {"status": pc["status"], "remainingSeconds": sisa, "incomeToday": income_today}

@app.route('/status/<pc_id>')
def status(pc_id): return jsonify(get_pc(pc_id))

@app.route('/buka/<pc_id>')
def buka(pc_id):
    global income_today
    if pc_id in pcs:
        now = time.time()
        if pcs[pc_id]["status"] == "unlocked" and pcs[pc_id]["expire"] > now:
            pcs[pc_id]["expire"] += 3600
        else:
            pcs[pc_id]["status"] = "unlocked"; pcs[pc_id]["expire"] = now + 3600
        income_today += 4000
    return jsonify(get_pc(pc_id))

@app.route('/kunci/<pc_id>')
def kunci(pc_id):
    if pc_id in pcs: pcs[pc_id]["status"] = "locked"; pcs[pc_id]["expire"] = 0
    return jsonify(get_pc(pc_id))

# === FITUR PESAN BARU ===
@app.route('/pesan', methods=['POST'])
def kirim_pesan():
    d = request.json
    pesan_list.append({"pc": d.get("pc_id"), "pesan": d.get("pesan"), "jam": time.strftime("%H:%M:%S")})
    # Simpan max 20 pesan terakhir
    if len(pesan_list) > 20: pesan_list.pop(0)
    print(f"PESAN dari {d.get('pc_id')}: {d.get('pesan')}")
    return jsonify({"ok": True})

@app.route('/pesan', methods=['GET'])
def lihat_pesan():
    return jsonify(pesan_list)

@app.route('/')
def dashboard():
    base = sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(__file__)
    with open(os.path.join(base, 'dashboard.html'), encoding='utf-8') as f:
        return f.read()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
