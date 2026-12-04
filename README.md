# 🎓 Asisten Informasi HIMASISFOR — Institut Teknologi dan Bisnis Visi Nusantara Bogor

Asisten tanya-jawab informasi organisasi kemahasiswaan berbasis **Conversational Hybrid Retrieval-Augmented Generation (RAG)** dengan perlindungan anti-halusinasi (*Cosine Gatekeeper*), sitasi sumber otomatis, serta dukungan **tiga mode antarmuka** (CLI Terminal, Web UI FastAPI, dan Dashboard Streamlit).

Sistem ini dirancang untuk mendukung sosialisasi dan layanan informasi resmi **HIMASISFOR (Himpunan Mahasiswa Sistem Informasi)** dan struktur **Ormawa** di **Institut Teknologi dan Bisnis Visi Nusantara Bogor**.

---

## ✨ Fitur Utama

1. **Hybrid Search Retrieval (`0.35 Vector + 0.65 BM25`):** Menggabungkan pencarian semantik (`paraphrase-multilingual-MiniLM-L12-v2` via ChromaDB) dengan pencarian kata kunci eksak (`BM25Okapi` via `EnsembleRetriever`).
2. **Dukungan Multi-Format (`.md`, `.pdf`, `.docx`, `.txt`):** Memproses dokumen Markdown terstruktur (`01_ormawa_itb_vinus.md` dan `02_profil_himasisfor.md`) maupun PDF/DOCX secara otomatis.
3. **Cosine Gatekeeper & Anti-Halusinasi:** Menyaring pertanyaan di luar cakupan dokumen (`MIN_RELEVANCE_SCORE = 0.12`) sebelum memanggil LLM dan mewajibkan sitasi `[Sumber: nama_file, Hal. X]`.
4. **Eskalasi Otomatis ke Narahubung Wilayah Cibinong:** Apabila pertanyaan belum tercakup di dokumen atau pengguna memberi umpan balik negatif, sistem menyediakan tautan langsung ke WhatsApp Narahubung HIMASISFOR Wilayah Cibinong (`6283878739522`).
5. **Resilient Groq Cloud LLM Chain:** Mendukung rotasi multi-API key (`GROQ_API_KEYS`) dan *fallback* model otomatis (`openai/gpt-oss-20b` → `qwen/qwen3.8-27b` → `openai/gpt-oss-120b`).

---

## 📁 Struktur Direktori Utama

```text
chatbot-rag-himasisfor/
├── main.py                               # Entry point CLI Terminal interaktif
├── app/
│   ├── main.py                           # Server REST API FastAPI (/api/chat, upload, docs)
│   ├── ui_app.py                         # Antarmuka visual berbasis Streamlit
│   ├── config.py                         # Konfigurasi terpusat (path, parameter RAG, keys)
│   ├── core/
│   │   ├── vector_db.py                  # Ekstraksi dokumen (.md/.pdf/.docx/.txt) & ChromaDB
│   │   └── rag_engine.py                 # Hybrid Search, Gatekeeper, Memory & Groq LLM
│   └── static/
│       └── index.html                    # Antarmuka Web UI
├── data/
│   ├── raw/
│   │   ├── 01_ormawa_itb_vinus.md        # Profil garis besar Ormawa (BEM, DPM, HIMA, UKM)
│   │   └── 02_profil_himasisfor.md       # Profil lengkap HIMASISFOR, struktur, proker, kontak & FAQ
│   ├── chunks/
│   │   └── sosialisasi_himasisfor_chunks.jsonl
│   └── eval/
│       └── golden_dataset.json           # Dataset evaluasi HIMASISFOR & Ormawa
├── scripts/
│   └── evaluate_rag.py                   # Benchmark Vector vs BM25 vs Hybrid RAG
└── tests/
    └── test_rag_pipeline.py              # Unit & integration tests (pytest)
```

---

## 🚀 Cara Menjalankan

```powershell
# 1. Buat & aktifkan virtual environment
python -m venv venv
.\venv\Scripts\activate

# 2. Instal dependensi
python -m pip install -r requirements.txt

# 3. Salin .env.example menjadi .env dan isi GROQ_API_KEY
copy .env.example .env

# 4. Jalankan Web UI FastAPI (Port 8000) atau Streamlit (Port 8501)
python -m uvicorn app.main:app --reload
# atau
python -m streamlit run app/ui_app.py
```
