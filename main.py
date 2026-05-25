from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from pydantic import BaseModel
from typing import Optional
import uuid

# ==========================================
# KONFIGURASI
# ==========================================
MONGO_URI = "mongodb+srv://ddimzuu:drmwnmas12@cluster0.rd9okdr.mongodb.net/?appName=Cluster0"  # ← GANTI INI

client = MongoClient(MONGO_URI)
db = client["personal_skincare_tracker"]
col_produk = db["produk_perawatan"]
col_jurnal = db["jurnal_harian"]

app = FastAPI()

# ==========================================
# CORS — izinkan React localhost konek ke sini
# ==========================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # port React kamu
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# MODEL DATA
# ==========================================
class Produk(BaseModel):
    session_id: str
    brand: str
    nama_produk: str
    kategori: str
    harga: Optional[int] = 0
    catatan: Optional[str] = ""
    status: Optional[str] = "Aktif"

class Jurnal(BaseModel):
    session_id: str
    catatan: str
    tanggal: Optional[str] = ""

# ==========================================
# ENDPOINT PRODUK
# ==========================================

# Simpan produk baru
@app.post("/produk")
def tambah_produk(data: Produk):
    produk_baru = data.dict()
    col_produk.insert_one(produk_baru)
    return {"status": "ok", "pesan": f"{data.brand} {data.nama_produk} berhasil disimpan!"}

# Ambil semua produk milik satu sesi
@app.get("/produk/{session_id}")
def get_produk(session_id: str):
    produk_list = list(col_produk.find(
        {"session_id": session_id, "status": "Aktif"},
        {"_id": 0}  # sembunyikan _id MongoDB
    ))
    return {"produk": produk_list, "total": len(produk_list)}

# Hapus produk (soft delete — ubah status jadi Nonaktif)
@app.delete("/produk/{session_id}/{nama_produk}")
def hapus_produk(session_id: str, nama_produk: str):
    col_produk.update_one(
        {"session_id": session_id, "nama_produk": nama_produk},
        {"$set": {"status": "Nonaktif"}}
    )
    return {"status": "ok", "pesan": f"{nama_produk} dihapus dari lemari."}

# ==========================================
# ENDPOINT JURNAL
# ==========================================

# Simpan jurnal harian
@app.post("/jurnal")
def tambah_jurnal(data: Jurnal):
    col_jurnal.insert_one(data.dict())
    return {"status": "ok", "pesan": "Jurnal berhasil dicatat!"}

# Ambil semua jurnal milik satu sesi
@app.get("/jurnal/{session_id}")
def get_jurnal(session_id: str):
    jurnal_list = list(col_jurnal.find(
        {"session_id": session_id},
        {"_id": 0}
    ))
    return {"jurnal": jurnal_list, "total": len(jurnal_list)}
