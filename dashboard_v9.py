import streamlit as st
import oqs
import socket
import json
from itertools import cycle
from deep_translator import GoogleTranslator

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

st.set_page_config(page_title="PQC Polyglot Browser", layout="wide", page_icon="🧠")

st.title("🧠 PQC Smart Browser")
st.markdown("### Feature: Session State & Instant Translation")

# --- 1. Initialize Session State ---
if 'data' not in st.session_state:
    st.session_state.data = None
if 'query' not in st.session_state:
    st.session_state.query = ""

# --- TRANSLATION FUNCTION ---
def translate_text(text, target_lang):
    if target_lang == "English": return text
    
    lang_map = {"Tamil": "ta", "Hindi": "hi"}
    try:
        translator = GoogleTranslator(source='en', target=lang_map[target_lang])
        return translator.translate(text)
    except Exception as e:
        return f"Translation Error: {str(e)}"

# --- UI Logic ---
query_input = st.text_input("Search...", placeholder="Try 'Artificial Intelligence' or 'Black Hole'")
go_btn = st.button("Smart Search 🚀", type="primary")

# --- 2. SEARCH LOGIC ---
if go_btn and query_input:
    st.session_state.query = query_input
    status = st.empty()
    bar = st.progress(0)
    
    try:
        # Handshake
        status.write("1. Establishing Secure Tunnel...")
        client_kem = oqs.KeyEncapsulation(KEM_ALGO)
        pub_key = client_kem.generate_keypair()
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            s.sendall(pub_key)
            
            data = s.recv(10048)
            resp = json.loads(data.decode())
            
            cipher = bytes.fromhex(resp['ciphertext'])
            sig = bytes.fromhex(resp['signature'])
            verify_key = bytes.fromhex(resp['signer_pub_key'])
            
            bar.progress(40)
            
            # Verify
            status.write("2. Verifying Identity...")
            verifier = oqs.Signature(SIG_ALGO)
            if verifier.verify(cipher, sig, verify_key):
                secret = client_kem.decap_secret(cipher)
                bar.progress(60)
                
                # Send Query
                status.write("3. Fetching Data...")
                enc_q = bytearray()
                for q, k in zip(query_input.encode(), cycle(secret)): enc_q.append(q^k)
                s.sendall(enc_q)
                
                # Receive
                enc_resp = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk: break
                    enc_resp += chunk
                    if chunk.strip().endswith(b'}'): break
                
                dec_resp = bytearray()
                for c, k in zip(enc_resp, cycle(secret)): dec_resp.append(c^k)
                
                bar.progress(100)
                status.empty()
                
                st.session_state.data = json.loads(dec_resp.decode('utf-8'))
                
            else:
                st.error("Authentication Failed!")

    except Exception as e:
        st.error(f"Error: {e}")

# --- 3. DISPLAY LOGIC ---
if st.session_state.data:
    data = st.session_state.data
    
    # Definition Card
    definition = data.get("definition")
    if definition:
        with st.container():
            col_def, col_trans = st.columns([3, 1])
            with col_def:
                st.markdown("### 💡 Quick Answer")
            with col_trans:
                lang_choice = st.selectbox("Translate:", ["English", "Tamil", "Hindi"], key="language_selector")

            final_text = translate_text(definition, lang_choice)
            st.info(final_text, icon="📖")
            st.caption("Source: Wikipedia Knowledge Graph")
        st.divider()

    # Tabs
    tab1, tab2 = st.tabs(["🌐 Web Results", "🖼️ Images"])
    
    with tab1:
        st.subheader(f"Results for '{st.session_state.query}'")
        for item in data.get("results", []):
            if item.get('is_safe'):
                st.markdown(f"### 🔗 [{item['title']}]({item['href']})")
                st.write(item['body'])
                st.divider()
            else:
                st.error(f"⛔ BLOCKED: {item['title']}")
    
    with tab2:
        st.subheader("Secure Images")
        images = data.get("images", [])
        if images:
            cols = st.columns(3)
            for i, img in enumerate(images):
                with cols[i % 3]:
                    # --- THE FIX IS HERE ---
                    st.image(img['image'], caption=img['title'], use_container_width=True)
        else:
            st.warning("No images found.")