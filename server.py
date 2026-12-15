from flask import Flask, jsonify, request
import time, os, sys, threading
try:
    import winsound
    HAS_SOUND = True
except:
    HAS_SOUND = False

app = Flask(__name__)

pcs = {f"PC0{i}": {"status": "locked", "expire": 0} for i in range(1, 4)}
income_today = 0
pesan_list = []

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

def bunyi_kasir():
    if not HAS_SOUND: return
    try:
        # 5x beep kenceng, gantian nada tinggi-rendah
        for _ in range(5):
            winsound.Beep(1500, 400)
            time.sleep(0.1)
            winsound.Beep(1000, 400)
            time.sleep(0.1)
    except: pass

# === INI FIX-NYA: 1 ROUTE UNTUK GET + POST ===
@app.route('/pesan', methods=['GET', 'POST'])
def handle_pesan():
    if request.method == 'POST':
        d = request.json or {}
        pesan_list.append({"pc": d.get("pc_id"), "pesan": d.get("pesan"), "jam": time.strftime("%H:%M:%S")})
        if len(pesan_list) > 20: pesan_list.pop(0)
        print(f"PESAN dari {d.get('pc_id')}: {d.get('pesan')}")
        threading.Thread(target=bunyi_kasir, daemon=True).start()
        return jsonify({"ok": True})
    else:
        return jsonify(pesan_list)

@app.route('/')
def dashboard():
    base = sys._MEIPASS if hasattr(sys, '_MEIPASS') else os.path.dirname(__file__)
    with open(os.path.join(base, 'dashboard.html'), encoding='utf-8') as f:
        return f.read()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
