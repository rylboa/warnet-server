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

import socket
import threading
import tkinter as tk
from tkinter import messagebox
import winsound
import random
import string
import time
import json
import os

HOST = "0.0.0.0"
PORT = 5000
FILE_VOUCHER = "voucher.json"

# ===== VOUCHER =====
def load_voucher():
    if not os.path.exists(FILE_VOUCHER):
        return {}
    try:
        with open(FILE_VOUCHER, "r") as f:
            return json.load(f)
    except:
        return {}

def save_voucher(data):
    with open(FILE_VOUCHER, "w") as f:
        json.dump(data, f, indent=2)

def buat_voucher(durasi_jam, harga=""):
    kode = ''.join(random.choices(string.ascii_uppercase, k=4)) + "-" + ''.join(random.choices(string.digits, k=4))
    data = load_voucher()
    data[kode] = {"durasi": durasi_jam * 3600, "dipakai": False, "dibuat": time.time(), "harga": harga}
    save_voucher(data)
    return kode

def cek_voucher(kode, nama_pc):
    data = load_voucher()
    kode = kode.strip().upper()
    if kode not in data:
        return False, "Kode tidak ditemukan!"
    if data[kode]["dipakai"]:
        return False, "Voucher sudah dipakai!"
    data[kode]["dipakai"] = True
    data[kode]["pc"] = nama_pc
    data[kode]["dipakai_pada"] = time.time()
    save_voucher(data)
    return True, data[kode]["durasi"]

# ===== UI SERVER =====
root = tk.Tk()
root.title("SERVER WARNET")
root.geometry("800x600")

tk.Label(root, text="SERVER WARNET - MONITOR PC", font=("Arial", 16, "bold")).pack(pady=10)

# Tabel Status PC
frame_tabel = tk.Frame(root)
frame_tabel.pack(fill="x", padx=20)
tk.Label(frame_tabel, text="PC", font=("Arial", 11, "bold"), width=15, anchor="w").grid(row=0, column=0)
tk.Label(frame_tabel, text="STATUS", font=("Arial", 11, "bold"), width=25, anchor="w").grid(row=0, column=1)
tk.Label(frame_tabel, text="TERAKHIR", font=("Arial", 11, "bold"), width=25, anchor="w").grid(row=0, column=2)

label_pc = {} # simpan label per PC
def update_status_pc(nama_pc, status):
    def _update():
        if nama_pc not in label_pc:
            row = len(label_pc) + 1
            l1 = tk.Label(frame_tabel, text=nama_pc, font=("Arial", 11), width=15, anchor="w")
            l1.grid(row=row, column=0)
            l2 = tk.Label(frame_tabel, text=status, font=("Arial", 11, "bold"), width=25, anchor="w")
            l2.grid(row=row, column=1)
            l3 = tk.Label(frame_tabel, text=time.strftime("%H:%M:%S"), font=("Arial", 11), width=25, anchor="w")
            l3.grid(row=row, column=2)
            label_pc[nama_pc] = (l2, l3)
        else:
            l2, l3 = label_pc[nama_pc]
            l2.config(text=status)
            l3.config(text=time.strftime("%H:%M:%S"))
            # Warna
            if "SELESAI" in status or "LOCK" in status:
                l2.config(fg="red")
            elif "MAIN" in status:
                l2.config(fg="green")
            else:
                l2.config(fg="black")
    root.after(0, _update)

# ===== BIKIN VOUCHER =====
tk.Label(root, text="\n--- BIKIN VOUCHER ---", font=("Arial", 13, "bold")).pack()

frame_voucher = tk.Frame(root)
frame_voucher.pack(pady=5)

def bikin_voucher_ui(jam, harga):
    kode = buat_voucher(jam, harga)
    messagebox.showinfo("Voucher Baru", f"VOUCHER {jam} JAM\nHarga: {harga}\n\nKODE:\n{kode}\n\nKasih ke pelanggan!")

tk.Button(frame_voucher, text="1 Jam\nRp 5.000", font=("Arial", 11, "bold"), bg="#2ecc71", fg="white", width=14, height=2, command=lambda: bikin_voucher_ui(1, "Rp 5.000")).grid(row=0, column=0, padx=5)
tk.Button(frame_voucher, text="2 Jam\nRp 9.000", font=("Arial", 11, "bold"), bg="#f39c12", fg="white", width=14, height=2, command=lambda: bikin_voucher_ui(2, "Rp 9.000")).grid(row=0, column=1, padx=5)
tk.Button(frame_voucher, text="3 Jam\nRp 12.000", font=("Arial", 11, "bold"), bg="#3498db", fg="white", width=14, height=2, command=lambda: bikin_voucher_ui(3, "Rp 12.000")).grid(row=0, column=2, padx=5)
tk.Button(frame_voucher, text="Seharian\nRp 25.000", font=("Arial", 11, "bold"), bg="#9b59b6", fg="white", width=14, height=2, command=lambda: bikin_voucher_ui(10, "Rp 25.000")).grid(row=0, column=3, padx=5)

tk.Label(root, text="Server jalan di port 5000. Jangan tutup jendela ini.", fg="gray").pack(pady=20)
label_log = tk.Label(root, text="Menunggu client...", fg="blue")
label_log.pack()

# ===== SOCKET SERVER =====
def beep_logout():
    threading.Thread(target=lambda: winsound.Beep(1000, 3000), daemon=True).start()

def handle_client(conn, addr):
    while True:
        try:
            data = conn.recv(1024).decode()
            if not data:
                break

            # CEK VOUCHER
            if data.startswith("CEK_VOUCHER|"):
                _, nama_pc, kode = data.split("|")
                valid, hasil = cek_voucher(kode, nama_pc)
                if valid:
                    conn.sendall(f"OK|{hasil}".encode())
                    update_status_pc(nama_pc, "MAIN")
                else:
                    conn.sendall(f"GAGAL|{hasil}".encode())

            # SELESAI
            elif data.startswith("SELESAI|"):
                nama_pc = data.split("|")[1]
                update_status_pc(nama_pc, "SELESAI / LOCKED")
                beep_logout()
                root.after(0, lambda pc=nama_pc: messagebox.showinfo("PC Selesai", f"{pc} telah selesai digunakan"))

            # CLIENT ONLINE
            elif data.startswith("ONLINE|"):
                nama_pc = data.split("|")[1]
                update_status_pc(nama_pc, "LOCKSCREEN")

        except Exception as e:
            print("Error:", e)
            break
    conn.close()

def start_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(20)
    print(f"Server jalan di {HOST}:{PORT}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

threading.Thread(target=start_server, daemon=True).start()
root.mainloop()
