import streamlit as st
import fal_client
import os

# --- 1. CONFIG HALAMAN (Wajib paling atas) ---
st.set_page_config(
    page_title="AI Video Studio",
    page_icon="✨",
    layout="wide", # Ini kuncinya biar lebar kaya dashboard pro
    initial_sidebar_state="expanded"
)

# --- SETUP API KEY ---
# Mengambil kunci dari brankas rahasia (secrets.toml)
os.environ["FAL_KEY"] = st.secrets["FAL_KEY"]

# --- 2. CUSTOM CSS (Biar tombol & font jadi elegan) ---
st.markdown("""
<style>
    /* Ganti warna tombol utama jadi gradasi merah-orange kaya di contoh */
    .stButton > button {
        background: linear-gradient(45deg, #FF4B2B, #FF416C); 
        color: white;
        border: none;
        border-radius: 10px;
        height: 3em;
        width: 100%;
        font-weight: bold;
        transition: 0.3s;
    }
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(255, 65, 108, 0.4);
    }
    /* Hapus padding atas biar full screen */
    .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR (Menu Kiri) ---
with st.sidebar:
    st.title("🎛️ Control Panel")
    st.info("💡 Tips: Gunakan foto produk dengan background bersih untuk hasil terbaik.")
    st.divider()
    model_choice = st.selectbox("Pilih Model AI", ["Minimax (Cepat & Stabil)", "Kling (Realistis - Antri)"])

# --- HEADER UTAMA ---
st.title("✨ Professional Video Generator")
st.markdown("Ubah foto produk menjadi video iklan sinematik dalam hitungan detik.")
st.divider()

# --- 3. LAYOUT DUA KOLOM (Kiri Input, Kanan Preview) ---
col1, col2 = st.columns([1, 1.5], gap="large")

# --- KOLOM KIRI (INPUT) ---
with col1:
    st.subheader("1. Upload Produk")
    uploaded_file = st.file_uploader("", type=["jpg", "png", "jpeg"])
    
    if uploaded_file:
        st.image(uploaded_file, caption="Preview Produk", use_container_width=True)

    st.subheader("2. Konfigurasi Video")
    
    # Pilihan Gaya Cepat (Preset)
    gaya = st.selectbox(
        "Gaya Visual",
        [
            "Cinematic Luxury (Mewah & Lambat)",
            "Fresh & Bright (Terang & Segar)",
            "Dark & Moody (Gelap & Elegan)",
            "Custom (Tulis Sendiri)"
        ]
    )

    # Logika Prompt Otomatis
    prompt_dasar = ""
    if gaya == "Cinematic Luxury":
        prompt_dasar = "Cinematic product shot, slow camera pan, golden hour lighting, luxury vibe, 4k, bokeh background"
    elif gaya == "Fresh & Bright":
        prompt_dasar = "Bright commercial advertisement, sunshine, fresh atmosphere, water droplets, high key lighting, 4k"
    elif gaya == "Dark & Moody":
        prompt_dasar = "Dark dramatic lighting, neon rim light, mysterious atmosphere, slow motion, smoke effect"
    
    prompt_text = st.text_area("Detail Prompt (Bisa diedit)", value=prompt_dasar, height=100)
    
    # Tombol Eksekusi
    generate_btn = st.button("🚀 GENERATE VIDEO")

# --- KOLOM KANAN (HASIL) ---
with col2:
    st.subheader("3. Hasil Visual")
    
    # Container kosong buat hasil nanti
    result_container = st.container(border=True)
    
    if generate_btn:
        if not uploaded_file:
            st.toast("⚠️ Upload foto dulu bos!", icon="❌")
        else:
            with result_container:
                # Tampilan loading yang lebih keren
                with st.status("🤖 AI sedang bekerja...", expanded=True) as status:
                    st.write("📤 Mengupload gambar...")
                    
                    # Simpan & Upload
                    temp_filename = "temp_upload.jpg"
                    with open(temp_filename, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    url_gambar = fal_client.upload_file(temp_filename)
                    st.write("🧠 Mengirim ke Neural Network...")
                    
                    # Generate
                    try:
                        handler = fal_client.submit(
                            "fal-ai/minimax/video-01/image-to-video",
                            arguments={
                                "image_url": url_gambar,
                                "prompt": prompt_text,
                            },
                        )
                        result = handler.get()
                        video_url = result['video']['url']
                        
                        status.update(label="✅ Selesai!", state="complete", expanded=False)
                        
                        # Tampilkan Video Besar
                        st.video(video_url, autoplay=True)
                        st.success("Video iklan lo udah jadi!")
                        st.link_button("⬇️ Download Video", video_url)
                        
                    except Exception as e:
                        st.error(f"Error: {e}")

    else:
        # Tampilan Placeholder kalau belum ada video
        result_container.info("👈 Upload foto dan klik tombol Generate di sebelah kiri.")
        # Gambar dummy biar gak kosong melompong (opsional)
        result_container.markdown(
            """
            <div style='background-color: #f0f2f6; height: 400px; border-radius: 10px; display: flex; align-items: center; justify-content: center; color: #888;'>
                <h3 style='text-align: center;'>Area Video akan muncul di sini</h3>
            </div>
            """, 
            unsafe_allow_html=True
        )