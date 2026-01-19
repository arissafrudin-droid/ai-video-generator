import streamlit as st
import fal_client
import os

# --- CONFIG HALAMAN ---
st.set_page_config(page_title="AI Video Studio", page_icon="✨", layout="wide")

# --- CSS BIAR GANTENG ---
st.markdown("""
<style>
    .stButton > button {
        background: linear-gradient(45deg, #FF4B2B, #FF416C); 
        color: white; border: none; border-radius: 10px; height: 3em; width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR (TEMPAT INPUT KEY) ---
with st.sidebar:
    st.title("🔑 Pengaturan")
    
    # INI BAGIAN PENTINGNYA: User suruh masukin kunci sendiri
    api_key_input = st.text_input("Masukkan Fal.ai API Key", type="password", help="Daftar di fal.ai untuk dapat key")
    
    if api_key_input:
        os.environ["FAL_KEY"] = api_key_input # Set kunci pake punya user
        st.success("Key Terhubung! ✅")
    else:
        st.warning("⚠️ Masukkan API Key dulu biar mesinnya jalan.")
        st.markdown("[Klik sini buat daftar Fal.ai](https://fal.ai)")

    st.divider()
    st.info("App ini menggunakan model Minimax/Hailuo via Fal.ai")

# --- HEADER ---
st.title("✨ Professional Video Generator")
st.write("Ubah foto produk jadi video iklan. (Gunakan API Key sendiri)")

# --- LAYOUT UTAMA ---
col1, col2 = st.columns([1, 1.5], gap="large")

with col1:
    st.subheader("1. Upload Produk")
    uploaded_file = st.file_uploader("", type=["jpg", "png", "jpeg"])
    if uploaded_file:
        st.image(uploaded_file, width=300)

    st.subheader("2. Konfigurasi")
    prompt_text = st.text_area("Prompt Video", value="Cinematic product shot, high quality, 4k, slow motion", height=100)
    generate_btn = st.button("🚀 GENERATE VIDEO")

with col2:
    st.subheader("3. Hasil")
    if generate_btn:
        if not api_key_input:
            st.error("❌ Eits! Masukin API Key dulu di menu sebelah kiri bro.")
        elif not uploaded_file:
            st.warning("⚠️ Upload foto dulu bos!")
        else:
            with st.spinner('Sedang memproses (Bayar pake kuota user)...'):
                try:
                    temp_filename = "temp_upload.jpg"
                    with open(temp_filename, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    url_gambar = fal_client.upload_file(temp_filename)
                    
                    handler = fal_client.submit(
                        "fal-ai/minimax/video-01/image-to-video",
                        arguments={"image_url": url_gambar, "prompt": prompt_text}
                    )
                    result = handler.get()
                    st.video(result['video']['url'])
                    st.success("Selesai! Saldo Fal kamu aman.")
                    
                except Exception as e:
                    st.error(f"Error: {e}. (Cek saldo API Key atau koneksi)")