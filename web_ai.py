import streamlit as st
import requests
import base64
from io import BytesIO
from PIL import Image
import random

# 1. Pengaturan Halaman Utama
st.set_page_config(
    page_title="LiyuuuAI • Teman AI Santai",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS (Tema Santai, Hangat, Teks Putih Jelas)
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top left, #1e1b4b, #171923 50%, #0f1117 100%);
        color: #f8fafc;
    }
    [data-testid="stSidebar"] {
        background: rgba(20, 22, 34, 0.85);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    .hero-banner {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(244, 114, 182, 0.15));
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 18px;
        padding: 18px;
        text-align: center;
        margin-bottom: 16px;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #fbbf24, #f472b6, #818cf8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }
    .right-card {
        background: rgba(30, 34, 50, 0.65);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 16px;
        margin-bottom: 14px;
    }
    [data-testid="stChatMessage"] {
        background: rgba(30, 34, 50, 0.75);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 12px 16px;
        margin-bottom: 10px;
        color: #f8fafc !important;
    }
    [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li {
        color: #f8fafc !important;
    }
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        background: rgba(45, 50, 75, 0.7);
        color: #f8fafc;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #f59e0b, #ec4899);
        color: white;
        border: none;
    }
</style>
""", unsafe_allow_html=True)

# 3. Ambil API Key Groq dari Secrets Streamlit Cloud (Aman dari blokir GitHub)
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", "")

# 4. Inisialisasi State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None
# 5. PANEL KIRI (Sidebar)
with st.sidebar:
    st.markdown("## ✨ LiyuuuAI `v2.5`")
    st.caption("Teman Curhat, Belajar & Kreatif")
    
    if st.button("➕ Mulai Obrolan Baru", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown("**🔥 TOPIK SERU HARI INI**")
    if st.button("🎬 Rekomendasi Film & Musik"):
        st.session_state.quick_prompt = "Kasih rekomendasi 3 film atau lagu seru buat nemenin waktu santai hari ini dong!"
    if st.button("🎮 Ide Game & Mabar"):
        st.session_state.quick_prompt = "Rekomendasiin game seru yang asyik dimainin bareng teman atau pas lagi santai!"
    if st.button("🍜 Ide Makan / Resep Simpel"):
        st.session_state.quick_prompt = "Lagi bingung mau makan apa nih, kasih ide makanan enak atau resep simpel!"
    if st.button("📚 Bantu Tugas / Belajar"):
        st.session_state.quick_prompt = "Bantu jelasin materi pelajaran atau tugas dengan bahasa yang gampang dipahami ya!"

    st.divider()
    st.markdown("**🎭 MODE ASISTEN**")
    mode = st.selectbox(
        "Pilih Kepribadian:",
        [
            "😎 Santai & Asyik (Default)",
            "🤗 Teman Curhat & Motivasi",
            "🎓 Mentor Belajar Sabar",
            "💡 Partner Ide Kreatif"
        ],
        label_visibility="collapsed"
    )
    kreativitas = st.slider("Gaya Bicara (Santai ↔ Kreatif)", 0.0, 1.0, 0.7)

    instruksi_mode = {
        "😎 Santai & Asyik (Default)": "Kamu adalah LiyuuuAI, teman AI yang santai, ramah, humoris, dan enak diajak ngobrol pakai bahasa Indonesia sehari-hari. Jawab dengan ringkas dan cepat.",
        "🤗 Teman Curhat & Motivasi": "Kamu adalah LiyuuuAI, pendengar yang baik, empatik, hangat, dan selalu memberi semangat positif dalam bahasa Indonesia.",
        "🎓 Mentor Belajar Sabar": "Kamu adalah LiyuuuAI, kakak tingkat/mentor yang pintar menjelaskan hal rumit jadi super simpel dan mudah dimengerti dalam bahasa Indonesia.",
        "💡 Partner Ide Kreatif": "Kamu adalah LiyuuuAI, teman brainstorming yang penuh ide segar, seru, dan out-of-the-box dalam bahasa Indonesia."
    }

    st.divider()
    st.caption("🎧 Mood: Lo-fi Chill • Cloud Engine ⚡")

# 6. PEMBAGIAN LAYAR UTAMA: KOLOM TENGAH (CHAT) & KOLOM KANAN (PROFIL + FITUR)
col_chat, col_right = st.columns([2.3, 1], gap="large")

with col_right:
    st.markdown("""
    <div class="right-card" style="text-align: center;">
        <div style="width: 72px; height: 72px; margin: 0 auto 8px auto; border-radius: 50%; background: linear-gradient(135deg, #6366f1, #ec4899); display: flex; align-items: center; justify-content: center; font-size: 36px; border: 2px solid #fbbf24;">
            🤖
        </div>
        <h4 style="margin: 0; color: #f8fafc;">LiyuuuAI • Teman AI-mu</h4>
        <p style="font-size: 0.8rem; color: #4ade80; margin: 4px 0 0 0;">⚡ Cloud Active</p>
    </div>
    """, unsafe_allow_html=True)

    quotes = [
        "✨ *Nikmati prosesnya, pelan-pelan asal konsisten!*",
        "☕ *Jangan lupa istirahat sejenak, pikiran segar bikin ide lancar.*",
        "🚀 *Setiap hal besar selalu dimulai dari langkah kecil hari ini.*"
    ]
    with st.container(border=True):
        st.markdown("**💬 Quote Santai**")
        st.caption(random.choice(quotes))

    with st.container(border=True):
        st.markdown("**📸 Analisis Foto / Gambar**")
        uploaded_file = st.file_uploader("Upload gambar:", type=["png", "jpg", "jpeg"], label_visibility="collapsed")
        if uploaded_file:
            img = Image.open(uploaded_file)
            st.image(img, caption="Gambar siap dianalisis", use_container_width=True)

    with st.container(border=True):
        st.markdown("**🎲 Mini Game & Tools**")
        if st.button("🧩 Main Tebak Kata / Riddle"):
            st.session_state.quick_prompt = "Kasih aku 1 tebak-tebakan seru atau riddle lucu buat ditebak!"
        if st.button("📝 Ringkas Teks / Catatan"):
            st.session_state.quick_prompt = "Aku mau minta tolong ringkasin teks atau catatan jadi poin-poin singkat. Siap?"

with col_chat:
    st.markdown("""
    <div class="hero-banner">
        <p class="hero-title">👋 Halo! Selamat Datang di LiyuuuAI</p>
        <p style="color: #cbd5e1; margin: 4px 0 0 0; font-size: 0.95rem;">Asisten & Teman Ngobrol Serba Bisa • Pilih topik di kiri atau langsung ketik pesan di bawah</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("🍿 Film Seru"):
            st.session_state.quick_prompt = "Rekomendasi film seru buat ditonton malam ini!"
    with c2:
        if st.button("🍕 Resep Makan"):
            st.session_state.quick_prompt = "Ide masakan simpel anak kos yang enak!"
    with c3:
        if st.button("🎮 Game Seru"):
            st.session_state.quick_prompt = "Rekomendasi game seru HP/PC!"
    with c4:
        if st.button("💭 Curhat Dong"):
            st.session_state.quick_prompt = "Hai LiyuuuAI, aku lagi pengen cerita nih, dengerin ya!"

    for message in st.session_state.messages:
        avatar = "🧑‍💻" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

# 7. KOTAK KETIK DI PALING BAWAH & PROSES JAWABAN SUPER CEPAT
user_input = st.chat_input("Ketik pesan atau tanyakan apa saja ke LiyuuuAI...")
prompt = user_input or st.session_state.quick_prompt
st.session_state.quick_prompt = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with col_chat:
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="🤖"):
            if not GROQ_API_KEY:
                st.warning("⚠️ API Key belum diatur di menu Secrets Streamlit Cloud!")
            else:
                with st.spinner("LiyuuuAI lagi ngetik..."):
                    try:
                        url = "/".join(["https://groq.com", "openai", "v1", "chat", "completions"])
                        headers = {
                            "Authorization": f"Bearer {GROQ_API_KEY}",
                            "Content-Type": "application/json"
                        }

                        messages_api = [{"role": "system", "content": instruksi_mode[mode]}]
                        for m in st.session_state.messages[-6:-1]:
                            messages_api.append({"role": m["role"], "content": m["content"]})

                        if uploaded_file:
                            buffered = BytesIO()
                            Image.open(uploaded_file).convert("RGB").save(buffered, format="JPEG")
                            img_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
                            model_dipakai = "meta-llama/llama-4-scout-17b-16e-instruct"
                            messages_api.append({
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": prompt},
                                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}
                                ]
                            })
                        else:
                            model_dipakai = "llama-3.3-70b-versatile"
                            messages_api.append({"role": "user", "content": prompt})

                        payload = {
                            "model": model_dipakai,
                            "messages": messages_api,
                            "temperature": kreativitas,
                            "max_tokens": 700
                        }

                        res = requests.post(url, headers=headers, json=payload, timeout=15)
                        if res.status_code == 200:
                            data = res.json()
                            pilihan_pertama = data["choices"][0]
                            jawaban = pilihan_pertama["message"]["content"]
                            st.markdown(jawaban)
                            st.session_state.messages.append({"role": "assistant", "content": jawaban})
                        else:
                            st.error(f"Error ({res.status_code}): {res.text}")
                    except Exception as e:
                        st.error(f"Koneksi terganggu: {e}")
