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

def buat_voucher(durasi_jam, harga):
    kode = ''.join(random.choices(string.ascii_uppercase, k=4)) + "-" + ''.join(random.choices(string.digits, k=4))
    data = load_voucher()
    data[kode] = {"durasi": durasi_jam * 3600, "dipakai": False, "dibuat": time.time(), "harga": harga, "jam": durasi_jam}
    save_voucher(data)
    return kode

# ===== UI =====
root = tk.Tk()
root.title("SERVER WARNET - VOUCHER & MONITOR")
root.geometry("900x700")
root.configure(bg="white")

# === 1. JUDUL ===
tk.Label(root, text="SERVER WARNET", font=("Arial", 20, "bold"), bg="white").pack(pady=5)
tk.Label(root, text="Port 5000 - Jangan tutup jendela ini", font=("Arial", 10), bg="white", fg="gray").pack()

# === 2. PANEL VOUCHER - PALING ATAS ===
frame_voucher = tk.LabelFrame(root, text="  🎟️  BIKIN VOUCHER - KLIK UNTUK BUAT KODE  ", font=("Arial", 12, "bold"), bg="#e8f8f5", padx=10, pady=10)
frame_voucher.pack(fill="x", padx=15, pady=10)

# Label kode terakhir yang dibuat - GEDE
label_kode_terakhir = tk.Label(frame_voucher, text="Belum ada voucher dibuat", font=("Arial", 22, "bold"), bg="#e8f8f5", fg="#e74c3c")
label_kode_terakhir.pack(pady=5)

label_info_voucher = tk.Label(frame_voucher, text="Klik tombol di bawah, kode langsung muncul di sini", font=("Arial", 11), bg="#e8f8f5")
label_info_voucher.pack()

frame_btn = tk.Frame(frame_voucher, bg="#e8f8f5")
frame_btn.pack(pady=10)

def bikin_voucher_ui(jam, harga):
    kode = buat_voucher(jam, harga)
    label_kode_terakhir.config(text=f"KODE: {kode}")
    label_info_voucher.config(text=f"Paket {jam} Jam - {harga} | Kasih kode ini ke pelanggan")
    # Popup juga biar gak kelewat
    messagebox.showinfo("Voucher Berhasil Dibuat", f"PAKET {jam} JAM\nHarga: {harga}\n\nKODE:\n{kode}")
    refresh_list_voucher()

tk.Button(frame_btn, text="1 JAM\nRp 5.000", font=("Arial", 12, "bold"), bg="#2ecc71", fg="white", width=13, height=2, command=lambda: bikin_voucher_ui(1, "Rp 5.000")).grid(row=0, column=0, padx=5)
tk.Button(frame_btn, text="2 JAM\nRp 9.000", font=("Arial", 12, "bold"), bg="#f39c12", fg="white", width=13, height=2, command=lambda: bikin_voucher_ui(2, "Rp 9.000")).grid(row=0, column=1, padx=5)
tk.Button(frame_btn, text="3 JAM\nRp 12.000", font=("Arial", 12, "bold"), bg="#3498db", fg="white", width=13, height=2, command=lambda: bikin_voucher_ui(3, "Rp 12.000")).grid(row=0, column=2, padx=5)
tk.Button(frame_btn, text="SEHARIAN\nRp 25.000", font=("Arial", 12, "bold"), bg="#9b59b6", fg="white", width=13, height=2, command=lambda: bikin_voucher_ui(10, "Rp 25.000")).grid(row=0, column=3, padx=5)

# === 3. DAFTAR VOUCHER ===
tk.Label(root, text="Daftar Voucher (10 Terakhir):", font=("Arial", 11, "bold"), bg="white", anchor="w").pack(fill="x", padx=15)
list_voucher = tk.Listbox(root, font=("Courier", 11), height=6)
list_voucher.pack(fill="x", padx=15, pady=5)

def refresh_list_voucher():
    list_voucher.delete(0, tk.END)
    data = load_voucher()
    # Ambil 10 terakhir
    items = list(data.items())[-10:]
    for kode, v in reversed(items):
        status = "SUDAH DIPAKAI" if v["dipakai"] else "BELUM DIPAKAI"
        list_voucher.insert(tk.END, f"{kode} | {v.get('jam','?')} Jam | {v.get('harga','')} | {status}")

refresh_list_voucher()

# === 4. MONITOR PC ===
tk.Label(root, text="Monitor PC:", font=("Arial", 11, "bold"), bg="white", anchor="w").pack(fill="x", padx=15, pady=(10,0))
frame_tabel = tk.Frame(root, bg="white")
frame_tabel.pack(fill="x", padx=15)
tk.Label(frame_tabel, text="PC", font=("Arial", 11, "bold"), width=15, anchor="w", bg="white").grid(row=0, column=0)
tk.Label(frame_tabel, text="STATUS", font=("Arial", 11, "bold"), width=25, anchor="w", bg="white").grid(row=0, column=1)
tk.Label(frame_tabel, text="JAM", font=("Arial", 11, "bold"), width=20, anchor="w", bg="white").grid(row=0, column=2)

label_pc = {}
def update_status_pc(nama_pc, status):
    def _update():
        if nama_pc not in label_pc:
            row = len(label_pc) + 1
            l1 = tk.Label(frame_tabel, text=nama_pc, font=("Arial", 11), width=15, anchor="w", bg="white")
            l1.grid(row=row, column=0)
            l2 = tk.Label(frame_tabel, text=status, font=("Arial", 11, "bold"), width=25, anchor="w", bg="white")
            l2.grid(row=row, column=1)
            l3 = tk.Label(frame_tabel, text=time.strftime("%H:%M:%S"), font=("Arial", 11), width=20, anchor="w", bg="white")
            l3.grid(row=row, column=2)
            label_pc[nama_pc] = (l2, l3)
        else:
            l2, l3 = label_pc[nama_pc]
            l2.config(text=status)
            l3.config(text=time.strftime("%H:%M:%S"))
            if "SELESAI" in status:
                l2.config(fg="red")
            elif "MAIN" in status:
                l2.config(fg="green")
            else:
                l2.config(fg="black")
    root.after(0, _update)

# ===== SOCKET =====
def beep_logout():
    threading.Thread(target=lambda: winsound.Beep(1000, 3000), daemon=True).start()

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
    root.after(0, refresh_list_voucher)
    return True, data[kode]["durasi"]

def handle_client(conn, addr):
    while True:
        try:
            data = conn.recv(1024).decode()
            if not data:
                break
            if data.startswith("CEK_VOUCHER|"):
                _, nama_pc, kode = data.split("|")
                valid, hasil = cek_voucher(kode, nama_pc)
                if valid:
                    conn.sendall(f"OK|{hasil}".encode())
                    update_status_pc(nama_pc, "MAIN")
                else:
                    conn.sendall(f"GAGAL|{hasil}".encode())
            elif data.startswith("SELESAI|"):
                nama_pc = data.split("|")[1]
                update_status_pc(nama_pc, "SELESAI / LOCKED")
                beep_logout()
                root.after(0, lambda pc=nama_pc: messagebox.showinfo("PC Selesai", f"{pc} telah selesai digunakan"))
            elif data.startswith("ONLINE|"):
                nama_pc = data.split("|")[1]
                update_status_pc(nama_pc, "LOCKSCREEN")
        except:
            break
    conn.close()

def start_server():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(20)
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

threading.Thread(target=start_server, daemon=True).start()
root.mainloop()
