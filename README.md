# Tanya MJT

Asisten informasi Metro Jabar Trans (MJT) Bandung Raya. Dikembangkan dari kerangka dasar Multazam
(Streamlit + LangChain + Gemini) dengan tambahan RAG (FAISS) dan knowledge base CSV di `kb_mjt/`.

## Struktur
| File | Fungsi |
|---|---|
| `project_app.py` | Antarmuka chat Streamlit (kerangka Multazam + RAG) |
| `rag.py` | Membaca KB, retrieval, menyusun prompt, guardrail data langsung |
| `build_index.py` | Mengubah CSV di `kb_mjt/` menjadi indeks FAISS (`faiss_mjt_db/`) |
| `evaluate.py` | Menguji 23 pertanyaan di `kb_mjt/uji_pertanyaan.csv` dan menghitung skor indikator |
| `test_rag.py` | Tes cepat tanpa API (struktur data, filter, prompt, alur) |
| `kb_mjt/` | Knowledge base: 13 CSV dari 24 sumber |

## Menjalankan
```bash
pip install -r requirements.txt
cp .env.example .env          # lalu isi GEMINI_API_KEY
python test_rag.py            # opsional: harus lulus semua
python build_index.py         # sekali, dan setiap isi kb_mjt berubah
streamlit run project_app.py
python evaluate.py            # uji 23 pertanyaan -> hasil_uji.csv
python evaluate.py --skor     # setelah kolom 'benar' diisi manual (1/0)
```

## Catatan
- `.env` berisi API key dan tidak boleh di-commit (sudah ada di `.gitignore`).
- Hanya informasi statis. Posisi bus dan estimasi tiba diarahkan ke kanal resmi.
- Data KB berstatus terverifikasi/konflik/belum diverifikasi; chatbot diinstruksikan menyebutnya.
