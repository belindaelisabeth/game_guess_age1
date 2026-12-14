import os
import random
import tkinter as tk
from tkinter import messagebox

from PIL import Image, ImageTk, ImageOps

# ---------- Pengaturan ----------
NAMA_FOLDER = "UTKFace"        # folder dataset, di sebelah game.py
NAMA_FOLDER_SAYA = "FotoSaya"  # folder foto milikmu, di sebelah game.py
PELUANG_FOTO_SAYA = 0.5       # 0.5 = 50% ronde menampilkan fotomu, 1.0 = selalu
JUMLAH_RONDE = 5
UKURAN_FOTO = 100  # pixel, harus kelipatan 8

# ---------- Muat foto ----------
base = os.path.dirname(os.path.abspath(__file__))


def muat_foto(folder):
    """Baca semua file .jpg di folder, ambil usia dari angka di depan nama file."""
    hasil = []
    if os.path.isdir(folder):
        for nama in os.listdir(folder):
            if not nama.lower().endswith(".jpg"):
                continue
            try:
                usia = int(nama.split("_")[0])
            except ValueError:
                continue
            hasil.append((os.path.join(folder, nama), usia))
    return hasil


# Dataset UTKFace
folder = os.path.join(base, NAMA_FOLDER)

# Kalau ada folder di dalam folder (UTKFace\UTKFace), pakai yang dalam
dalam = os.path.join(folder, NAMA_FOLDER)
if os.path.isdir(dalam):
    folder = dalam

data = muat_foto(folder)

# Foto milikmu
data_saya = muat_foto(os.path.join(base, NAMA_FOLDER_SAYA))

if not data and not data_saya:
    raise SystemExit(
        "Tidak ada foto ditemukan.\n"
        f"Dataset dicari di: {folder}\n"
        f"Foto saya dicari di: {os.path.join(base, NAMA_FOLDER_SAYA)}\n"
        "Pastikan folder ada di sebelah game.py."
    )


class Game:
    def __init__(self, root):
        self.root = root
        root.title("Tebak Usia dari Foto")
        root.resizable(False, False)

        self.ronde = 0
        self.skor = 0
        self.usia_asli = None
        self.sudah_dijawab = False

        self.lbl_info = tk.Label(root, font=("Arial", 14, "bold"))
        self.lbl_info.pack(pady=(12, 4))

        self.lbl_foto = tk.Label(root, width=UKURAN_FOTO, height=UKURAN_FOTO)
        self.lbl_foto.config(width=UKURAN_FOTO // 8, height=UKURAN_FOTO // 16)
        self.lbl_foto.pack(padx=12)

        frm = tk.Frame(root)
        frm.pack(pady=8)
        tk.Label(frm, text="Tebakan usia:", font=("Arial", 12)).pack(side="left")
        self.entry = tk.Entry(frm, width=6, font=("Arial", 14), justify="center")
        self.entry.pack(side="left", padx=6)
        self.entry.bind("<Return>", lambda e: self.tombol_aksi())

        self.btn = tk.Button(root, text="Tebak", font=("Arial", 12),
                             width=14, command=self.tombol_aksi)
        self.btn.pack(pady=4)

        self.lbl_hasil = tk.Label(root, text="", font=("Arial", 12),
                                  wraplength=340, height=3)
        self.lbl_hasil.pack(pady=(4, 12))

        self.ronde_baru()

    def pilih_foto(self):
        """Pilih foto: kadang foto milikmu, selebihnya dari dataset."""
        if data_saya and (random.random() < PELUANG_FOTO_SAYA or not data):
            return random.choice(data_saya)
        return random.choice(data)

    def ronde_baru(self):
        self.ronde += 1
        self.sudah_dijawab = False
        path, self.usia_asli = self.pilih_foto()

        img = Image.open(path).convert("RGB")
        # Potong jadi persegi (fokus ke bagian atas agar wajah tidak gepeng)
        img = ImageOps.fit(img, (UKURAN_FOTO, UKURAN_FOTO), centering=(0.5, 0.2))
        self.foto = ImageTk.PhotoImage(img)
        self.lbl_foto.config(image=self.foto, width=UKURAN_FOTO, height=UKURAN_FOTO)

        self.lbl_info.config(
            text=f"Ronde {self.ronde}/{JUMLAH_RONDE}   |   Skor: {self.skor}")
        self.lbl_hasil.config(text="")
        self.entry.config(state="normal")
        self.entry.delete(0, "end")
        self.entry.focus()
        self.btn.config(text="Tebak")

    def tombol_aksi(self):
        if self.sudah_dijawab:
            if self.ronde >= JUMLAH_RONDE:
                self.selesai()
            else:
                self.ronde_baru()
        else:
            self.cek_tebakan()

    def cek_tebakan(self):
        teks = self.entry.get().strip()
        if not teks.isdigit():
            self.lbl_hasil.config(text="Masukkan usia dalam angka, ya.")
            return

        tebakan = int(teks)
        selisih = abs(tebakan - self.usia_asli)

        if selisih <= 3:
            poin, komentar = 10, "Hampir tepat!"
        elif selisih <= 10:
            poin, komentar = 5, "Lumayan dekat."
        else:
            poin, komentar = 0, "Meleset jauh."

        self.skor += poin
        self.sudah_dijawab = True
        self.entry.config(state="disabled")
        self.lbl_info.config(
            text=f"Ronde {self.ronde}/{JUMLAH_RONDE}   |   Skor: {self.skor}")
        self.lbl_hasil.config(
            text=f"{komentar} +{poin} poin\n"
                 f"Usia asli: {self.usia_asli} (selisih {selisih} tahun)")
        self.btn.config(
            text="Lanjut" if self.ronde < JUMLAH_RONDE else "Lihat skor akhir")

    def selesai(self):
        maks = JUMLAH_RONDE * 10
        main_lagi = messagebox.askyesno(
            "Selesai",
            f"Skor akhir: {self.skor} dari {maks}\n\nMain lagi?")
        if main_lagi:
            self.ronde = 0
            self.skor = 0
            self.ronde_baru()
        else:
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Game(root)
    root.mainloop()
