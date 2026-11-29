import streamlit as st
from groq import Groq
import base64
from io import BytesIO
from PIL import Image
import random
import time

# 1. Pengaturan Halaman Utama
st.set_page_config(
    page_title="LiyuuuAI • Teman Ngobrol Seru",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS (Aurora Glass & Modern Chat)
st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
    }

    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-7px); }
        100% { transform: translateY(0px); }
    }

    @keyframes pulseGlow {
        0% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.45); }
        50% { box-shadow: 0 0 36px rgba(236, 72, 153, 0.7); }
        100% { box-shadow: 0 0 20px rgba(99, 102, 241, 0.45); }
    }

    /* Latar Belakang Aurora Deep Space */
    .stApp {
        background: 
            radial-gradient(circle at 12% 12%, rgba(99, 102, 241, 0.28) 0%, transparent 45%),
            radial-gradient(circle at 88% 15%, rgba(236, 72, 153, 0.22) 0%, transparent 45%),
            radial-gradient(circle at 50% 95%, rgba(6, 182, 212, 0.22) 0%, transparent 50%),
            #090d16;
        color: #f8fafc;
    }

    header[data-testid="stHeader"] {
        background: transparent !important;
    }

    /* Sidebar Kaca Buram */
    [data-testid="stSidebar"] {
        background: rgba(13, 18, 30, 0.82) !important;
        backdrop-filter: blur(22px);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    /* Banner Hero Berpendar Cyan-Ungu */
    .hero-banner {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.14), rgba(99, 102, 241, 0.16), rgba(236, 72, 153, 0.12));
        backdrop-filter: blur(18px);
        border: 1px solid rgba(103, 232, 249, 0.25);
        border-radius: 26px;
        padding: 24px 28px;
        margin-bottom: 18px;
        text-align: center;
        box-shadow: 0 10px 35px -10px rgba(6, 182, 212, 0.25);
    }
    .pill-tag {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(255, 255, 255, 0.08);
        color: #a5f3fc;
        font-size: 0.76rem;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 999px;
        margin-bottom: 10px;
        border: 1px solid rgba(165, 243, 252, 0.25);
    }
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff, #e0f2fe, #f9a8d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        color: #cbd5e1;
        font-size: 0.95rem;
        margin: 6px 0 0 0;
    }

    /* Kartu Kanan dengan Efek Hover & Glow */
    .glass-widget {
        background: rgba(255, 255, 255, 0.045);
        backdrop-filter: blur(18px);
        border: 1px solid rgba(255, 255, 255, 0.09);
        border-radius: 24px;
        padding: 20px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
    }
    .glass-widget:hover {
        transform: translateY(-4px);
        border-color: rgba(165, 180, 252, 0.45);
        background: rgba(255, 255, 255, 0.07);
    }

    /* Avatar Melayang */
    .floating-avatar {
        width: 82px;
        height: 82px;
        margin: 0 auto 12px auto;
        border-radius: 26px;
        background: linear-gradient(135deg, #6366f1, #ec4899, #06b6d4);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 40px;
        animation: float 3.5s ease-in-out infinite, pulseGlow 4s infinite;
    }

    /* Gelembung Chat Modern */
    [data-testid="stChatMessage"] {
        background: rgba(26, 33, 54, 0.68) !important;
        backdrop-filter: blur(14px);
        border: 1px solid rgba(255, 255, 255, 0.09) !important;
        border-radius: 22px !important;
        padding: 14px 18px !important;
        margin-bottom: 12px !important;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
    }
    [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li {
        color: #f8fafc !important;
        font-size: 0.96rem;
        line-height: 1.65;
    }

    /* Tombol Pil Berwarna */
    .stButton > button {
        width: 100%;
        border-radius: 14px !important;
        border: 1px solid rgba(255, 255, 255, 0.11) !important;
        background: rgba(255, 255, 255, 0.06) !important;
        color: #f1f5f9 !important;
        font-weight: 600 !important;
        padding: 0.58rem 0.9rem !important;
        transition: all 0.25s ease !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #6366f1, #ec4899) !important;
        color: #ffffff !important;
        border-color: transparent !important;
        transform: translateY(-2px);
        box-shadow: 0 10px 22px -5px rgba(236, 72, 153, 0.5) !important;
    }

    /* Kotak Ketik Bawah */
    [data-testid="stChatInput"] textarea {
        border-radius: 22px !important;
        background: rgba(18, 24, 42, 0.92) !important;
        border: 1px solid rgba(103, 232, 249, 0.35) !important;
        color: #ffffff !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Ambil API Key Groq dari Secrets Streamlit Cloud
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", "")

# 4. Inisialisasi State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "quick_prompt" not in st.session_state:
    st.session_state.quick_prompt = None
# 5. PANEL KIRI (Sidebar)
with st.sidebar:
    st.markdown("### ✨ LiyuuuAI `2.5`")
    st.caption("Teman nongkrong digital yang selalu nyambung.")
    
    if st.button("➕ Mulai Chat Baru", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**🔥 Topik Seru**")
    if st.button("🎬 Film & Lagu Santai"):
        st.session_state.quick_prompt = "Kasih rekomendasi 3 film atau lagu asik buat nemenin waktu santai hari ini dong!"
    if st.button("🎮 Ide Game & Mabar"):
        st.session_state.quick_prompt = "Rekomendasiin game seru yang asik dimainin bareng temen atau pas lagi gabut!"
    if st.button("🍜 Ide Makan Simpel"):
        st.session_state.quick_prompt = "Lagi bingung mau makan apa nih, kasih ide makanan enak atau resep simpel!"
    if st.button("📚 Bantu Paham Tugas"):
        st.session_state.quick_prompt = "Bantu jelasin materi pelajaran atau tugas pakai bahasa yang gampang banget dipahami ya!"

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**🎭 Vibe Ngobrol**")
    mode = st.selectbox(
        "Pilih Kepribadian:",
        [
            "😎 Santai & Asyik",
            "🤗 Teman Curhat",
            "🎓 Mentor Belajar",
            "💡 Partner Ide Gila"
        ],
        label_visibility="collapsed"
    )
    kreativitas = st.slider("Creativity", 0.0, 1.0, 0.85)

    aturan_dasar = """
    PENTING: Jangan pernah menjawab seperti robot, asisten customer service, atau artikel Wikipedia! 
    Gunakan bahasa gaul Indonesia yang santai, natural, dan mengalir seperti chat WhatsApp sama teman dekat (pakai 'aku-kamu' atau bahasa santai kayak 'nih', 'sih', 'dong', 'banget', 'wkwk' secukupnya). 
    Hindari daftar poin panjang kecuali diminta. Jawab langsung ke intinya, singkat, hangat, dan asik!
    """

    instruksi_mode = {
        "😎 Santai & Asyik": f"Kamu adalah LiyuuuAI, teman tongkrongan digital yang seru, humoris, dan nyambung diajak ngobrol apa aja. {aturan_dasar}",
        "🤗 Teman Curhat": f"Kamu adalah LiyuuuAI, sahabat dekat yang paling jago dengerin curhat, empatik, suportif, dan nggak menghakimi. {aturan_dasar}",
        "🎓 Mentor Belajar": f"Kamu adalah LiyuuuAI, kakak tingkat pintar yang jelasin materi susah pakai bahasa tongkrongan yang gampang banget dicerna. {aturan_dasar}",
        "💡 Partner Ide Gila": f"Kamu adalah LiyuuuAI, teman brainstorming yang otaknya encer, penuh ide segar, seru, dan out-of-the-box. {aturan_dasar}"
    }

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("🎧 Vibe: Lo-fi Chill • Human Typing Active")

# 6. PEMBAGIAN LAYAR: KOLOM TENGAH (CHAT) & KOLOM KANAN (WIDGET)
col_chat, col_right = st.columns([2.4, 1], gap="large")

with col_right:
    st.markdown("""
    <div class="glass-widget" style="text-align: center;">
        <div class="floating-avatar">🤖</div>
        <h4 style="margin: 0; color: #ffffff; font-weight: 800; font-size: 1.15rem;">LiyuuuAI</h4>
        <p style="font-size: 0.82rem; color: #94a3b8; margin: 4px 0 12px 0;">Bestie AI Serba Bisa</p>
        <span style="background: rgba(52, 211, 153, 0.16); color: #34d399; padding: 5px 14px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;">● Online & Siap Gas</span>
    </div>
    """, unsafe_allow_html=True)

    quotes = [
        "✨ Nikmati prosesnya, pelan-pelan asal jalan terus!",
        "☕ Jangan lupa istirahat sebentar, pikiran segar bikin ide lancar.",
        "🚀 Hal keren selalu dimulai dari langkah kecil hari ini."
    ]
    st.markdown(f"""
    <div class="glass-widget">
        <div style="font-weight: 700; font-size: 0.9rem; margin-bottom: 6px; color: #fde68a;">✨ Mood Booster</div>
        <div style="font-size: 0.85rem; color: #e2e8f0; line-height: 1.5;">{random.choice(quotes)}</div>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        st.markdown("**📸 Kirim Foto ke LiyuuuAI**")
        uploaded_file = st.file_uploader("Upload gambar:", type=["png", "jpg", "jpeg"], label_visibility="collapsed")
        if uploaded_file:
            img = Image.open(uploaded_file)
            st.image(img, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**🎲 Main & Pintasan**")
    if st.button("🧩 Tebak-tebakan / Riddle"):
        st.session_state.quick_prompt = "Kasih aku 1 tebak-tebakan seru atau riddle lucu buat ditebak!"
    if st.button("📝 Ringkas Catatan"):
        st.session_state.quick_prompt = "Aku mau minta tolong ringkasin teks atau catatan jadi poin-poin singkat. Siap?"

with col_chat:
    st.markdown("""
    <div class="hero-banner">
        <span class="pill-tag">✨ AI Bestie • Ultra Fast</span>
        <p class="hero-title">Hai! Lagi pengen bahas apa nih?</p>
        <p class="hero-sub">Mau tanya tugas, cari ide seru, atau sekadar cerita santai—gas langsung ketik di bawah!</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        if st.button("🍿 Film Seru"):
            st.session_state.quick_prompt = "Rekomendasi film seru buat ditonton malam ini!"
    with c2:
        if st.button("🍕 Ide Makan"):
            st.session_state.quick_prompt = "Ide masakan simpel anak kos yang enak!"
    with c3:
        if st.button("🎮 Game Asik"):
            st.session_state.quick_prompt = "Rekomendasi game seru HP/PC!"
    with c4:
        if st.button("💭 Curhat Dong"):
            st.session_state.quick_prompt = "Hai LiyuuuAI, aku lagi pengen cerita nih, dengerin ya!"

    st.markdown("<br>", unsafe_allow_html=True)

    for message in st.session_state.messages:
        avatar = "🧑‍💻" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

# 7. KOTAK KETIK DI PALING BAWAH & RITME MENGETIK ALAMI MANUSIA
user_input = st.chat_input("Ketik obrolanmu di sini...")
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
                try:
                    client = Groq(api_key=GROQ_API_KEY)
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
                        model_dipakai = "openai/gpt-oss-120b"
                        messages_api.append({"role": "user", "content": prompt})

                    with st.spinner("LiyuuuAI lagi ngetik..."):
                        time.sleep(1.1)

                    def stream_chat():
                        stream = client.chat.completions.create(
                            model=model_dipakai,
                            messages=messages_api,
                            temperature=kreativitas,
                            max_tokens=700,
                            stream=True
                        )
                                                for chunk in stream:
                            pilihan = next(iter(chunk.choices), None)
                            if pilihan and pilihan.delta and pilihan.delta.content:
                                teks = pilihan.delta.content
                                for huruf in teks:
                                    yield huruf
                                    if huruf in ".!?":
                                        time.sleep(0.18)
                                    elif huruf in ",\n":
                                        time.sleep(0.09)
                                    else:
                                        time.sleep(0.022)
                    jawaban = st.write_stream(stream_chat())
                    st.session_state.messages.append({"role": "assistant", "content": jawaban})
                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")
