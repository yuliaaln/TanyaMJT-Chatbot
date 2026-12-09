"""
Tanya MJT - Asisten informasi Metro Jabar Trans Bandung Raya
Dikembangkan dari kerangka dasar Multazam (Streamlit + LangChain + Gemini) dengan tambahan RAG.
Cara jalankan : streamlit run project_app.py
"""
import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

import rag

st.set_page_config(page_title="Tanya MJT", page_icon="🚌")


# Streamlit menjalankan ulang seluruh skrip di setiap interaksi.
# cache_resource membuat indeks FAISS dan klien Gemini dimuat SEKALI saja.
@st.cache_resource(show_spinner="Memuat basis pengetahuan MJT...")
def load_resources():
    vector_db = rag.load_index(rag.get_embeddings())
    return vector_db, rag.get_llm(), rag.build_system_prompt()


if not rag.INDEX_DIR.exists():
    st.error("Indeks belum dibuat. Jalankan dulu di terminal:  python build_index.py")
    st.stop()
try:
    vector_db, client_gemini, system_prompt = load_resources()
except Exception as err:
    st.error(f"Gagal memuat aplikasi. Cek GEMINI_API_KEY di file .env. Detail: {err}")
    st.stop()


def tampilkan_sumber(sumber):
    """Sumber diambil dari metadata data (bukan karangan LLM), jadi tautannya pasti benar."""
    if not sumber:
        return
    with st.expander("Lihat sumber"):
        for s in sumber:
            peringatan = "" if s["cara_akses"] == "dibaca_penuh" else " (hanya cuplikan, perlu dicek ulang)"
            judul = f"[{s['judul']}]({s['url']})" if s["url"] else s["judul"]
            st.markdown(f"- {judul} · {s['penerbit']} · {s['tanggal_terbit']}{peringatan}")


# ChatBot
st.title("Tanya MJT")
st.markdown("Asisten informasi Metro Jabar Trans Bandung Raya")

with st.sidebar:
    st.header("Tentang Tanya MJT")
    st.write("Menjawab informasi statis layanan MJT: rute dan halte kunci, tarif, "
             "cara bayar, dan aturan transfer.")
    st.caption("Tarif dan aturan bisa berubah. Untuk posisi bus dan jadwal terbaru, "
               "cek kanal resmi Dishub Jabar atau aplikasi MitraDarat.")
    st.subheader("Coba tanyakan")
    for contoh in ["Apa bedanya bus koridor dan feeder?",
                   "Berapa tarif MJT untuk pelajar?",
                   "Pindah rute bayar lagi nggak?",
                   "Bisa bayar pakai QRIS?"]:
        if st.button(contoh, use_container_width=True):
            st.session_state["pending_prompt"] = contoh
    if st.button("Mulai percakapan baru"):
        st.session_state.pop("chat_history", None)
        st.session_state.pop("sumber_log", None)
        st.rerun()

## Chat input ##
# Buat chat history kalau belum ada (riwayat BERSIH: tanpa konteks RAG)
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [SystemMessage(content=system_prompt)]
    st.session_state["sumber_log"] = {}     # {indeks pesan AI: daftar sumber}

# menampilkan history chat
for i, chat in enumerate(st.session_state["chat_history"]):
    if type(chat) is SystemMessage:
        continue
    elif type(chat) is HumanMessage:
        role = "user"
    elif type(chat) is AIMessage:
        role = "assistant"
    with st.chat_message(name=role):
        st.markdown(body=chat.text)
        if role == "assistant":
            tampilkan_sumber(st.session_state["sumber_log"].get(i))

# minta prompt dari user (ketik sendiri atau klik contoh pertanyaan di sidebar)
user_prompt = st.chat_input(placeholder="Tanya seputar Metro Jabar Trans...") \
    or st.session_state.pop("pending_prompt", None)
if not user_prompt:
    st.stop()
if len(user_prompt) > 500:
    st.warning("Pertanyaan terlalu panjang. Mohon ringkas di bawah 500 karakter.")
    st.stop()
with st.chat_message(name="user"):
    st.markdown(body=user_prompt)

# retrieval + invoke response LLM, lalu tampilkan response AI
try:
    with st.chat_message(name="assistant"):
        with st.spinner("Mencari informasi..."):
            jawaban, sumber = rag.ask(client_gemini, vector_db,
                                      st.session_state["chat_history"], user_prompt)
        st.markdown(body=jawaban)
        tampilkan_sumber(sumber)
except Exception as err:
    st.error("Maaf, ada kendala saat menghubungi Gemini (mungkin kuota habis). "
             f"Coba lagi sebentar lagi. Detail: {err}")
    st.stop()

# simpan ke riwayat hanya setelah berhasil
st.session_state["chat_history"].append(HumanMessage(user_prompt))
st.session_state["chat_history"].append(AIMessage(content=jawaban))
st.session_state["sumber_log"][len(st.session_state["chat_history"]) - 1] = sumber
