from flask import Flask, jsonify, request
import time, os, sys, threading
try:
    import winsound
    HAS_SOUND = True
except:
    HAS_SOUND = False

# ===== TAMBAHAN UNTUK POPUP DI SERVER =====
try:
    import tkinter as tk
    from tkinter import messagebox
    HAS_TK = True
except:
    HAS_TK = False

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

PAKET = {
    "1jam": {"label": "1 Jam", "durasi": 3600, "harga": 5000},
    "2jam": {"label": "2 Jam", "durasi": 7200, "harga": 9000},
    "3jam": {"label": "3 Jam", "durasi": 10800, "harga": 12000},
    "seharian": {"label": "Seharian (10 Jam)", "durasi": 36000, "harga": 25000},
}

@app.route('/buka/<pc_id>')
def buka(pc_id):
    global income_today
    if pc_id in pcs:
        paket = PAKET.get(request.args.get("paket", "1jam"), PAKET["1jam"])
        now = time.time()
        if pcs[pc_id]["status"] == "unlocked" and pcs[pc_id]["expire"] > now:
            pcs[pc_id]["expire"] += paket["durasi"]
        else:
            pcs[pc_id]["status"] = "unlocked"; pcs[pc_id]["expire"] = now + paket["durasi"]
        income_today += paket["harga"]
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

# ===== TAMBAHAN BARU: BEEP SELESAI 3 DETIK =====
def bunyi_selesai():
    if not HAS_SOUND: return
    try:
        winsound.Beep(1000, 3000)  # beeeeep panjang 3 detik
    except: pass

def popup_selesai(pc_id):
    if not HAS_TK: return
    try:
        # Bikin root tersembunyi sendiri biar gak ganggu Flask
        popup_root = tk.Tk()
        popup_root.withdraw()
        popup_root.attributes("-topmost", True)
        messagebox.showinfo("PC Selesai", f"{pc_id} telah selesai digunakan", parent=popup_root)
        popup_root.destroy()
    except: pass

# ===== TAMBAHAN BARU: ENDPOINT SELESAI =====
@app.route('/selesai', methods=['POST'])
def selesai():
    d = request.json or {}
    pc_id = d.get("pc_id", "PC ?")

    # 1. Kunci PC di server
    if pc_id in pcs:
        pcs[pc_id]["status"] = "locked"
        pcs[pc_id]["expire"] = 0

    # 2. Masukin ke log pesan biar keliatan di dashboard juga
    pesan_list.append({"pc": pc_id, "pesan": "✅ TELAH SELESAI DIGUNAKAN", "jam": time.strftime("%H:%M:%S")})
    if len(pesan_list) > 20: pesan_list.pop(0)
    print(f"SELESAI dari {pc_id}: PC telah selesai digunakan")

    # 3. Beep panjang 3 detik (thread biar Flask gak freeze)
    threading.Thread(target=bunyi_selesai, daemon=True).start()

    # 4. Popup di server
    threading.Thread(target=popup_selesai, args=(pc_id,), daemon=True).start()

    return jsonify({"ok": True, "status": "locked"})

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
