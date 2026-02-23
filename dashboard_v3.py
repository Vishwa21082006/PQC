import streamlit as st
import oqs
import socket
import json
import time

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

st.set_page_config(page_title="PQC Browser V3", layout="wide", page_icon="🔐")

st.title("🚀 PQC Browser V3: Dynamic Content Fetching")
st.markdown("### Feature: Fetches custom content over Authenticated PQC Tunnel")
st.info("Ensure 'server_v3.py' is running before searching!")

# --- THE SEARCH BAR ---
url_input = st.text_input("Enter URL", placeholder="https://quantum-bank.com")
go_btn = st.button("Go 🚀", type="primary")

if go_btn and url_input:
    st.divider()
    
    status = st.empty()
    bar = st.progress(0)
    
    try:
        # --- PHASE 1: HANDSHAKE ---
        client_kem = oqs.KeyEncapsulation(KEM_ALGO)
        public_key = client_kem.generate_keypair()
        status.write("1. Handshaking and Key Exchange...")
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            s.sendall(public_key)
            
            data = s.recv(10048)
            response = json.loads(data.decode())
            
            ciphertext = bytes.fromhex(response['ciphertext'])
            signature = bytes.fromhex(response['signature'])
            signer_pub_key = bytes.fromhex(response['signer_pub_key'])
            bar.progress(30)
            
            # 2. VERIFY SIGNATURE (Authentication)
            status.write("2. Verifying Server Identity...")
            verifier = oqs.Signature(SIG_ALGO)
            is_valid = verifier.verify(ciphertext, signature, signer_pub_key)
            bar.progress(60)

            if is_valid:
                # 3. Decapsulate
                shared_secret = client_kem.decap_secret(ciphertext)
                
                # --- PHASE 2: CONTENT REQUEST & FETCHING ---
                
                status.write("3. Sending Encrypted URL Request...")
                
                # A. Encrypt URL using Shared Secret
                url_bytes = url_input.encode()
                encrypted_url = bytes(a ^ b for a, b in zip(url_bytes, shared_secret))
                s.sendall(encrypted_url)
                
                # B. Receive Encrypted Content
                status.write("4. Receiving and Decrypting Secure Content...")
                encrypted_content = s.recv(10048)
                
                # C. Decrypt Content
                decrypted_content = bytes(a ^ b for a, b in zip(encrypted_content, shared_secret))
                
                bar.progress(100)
                st.balloons()
                
                # 5. Display Dynamic Results
                st.markdown(f"""
                <div style="background-color:#d4edda;padding:20px;border-radius:10px;border:1px solid #c3e6cb">
                    <h2 style="color:#155724">✅ Connection Secure! Content Fetched.</h2>
                    <p><b>URL Requested:</b> <code>{url_input}</code></p>
                    <hr>
                    <h3 style="color:#003366">Fetched Secure Content:</h3>
                    <p style="font-size:18px"><b>{decrypted_content.decode()}</b></p>
                    <hr>
                    <p><i>Tunnel secured by {KEM_ALGO} and {SIG_ALGO}.</i></p>
                </div>
                """, unsafe_allow_html=True)
                
            else:
                st.error("❌ CRITICAL WARNING: Signature Verification Failed! Connection Terminated.")
                
    except ConnectionRefusedError:
        st.error("❌ Server is offline. Run 'python server_v3.py' first.")
    except Exception as e:
        st.error(f"Connection Error: {e}")


### 🚀 Final Run Instructions:
