import streamlit as st
import oqs
import socket
import json
import time
from itertools import cycle

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

st.set_page_config(page_title="PQC Safe Browser", layout="wide", page_icon="🛡️")

st.title("🛡️ PQC Safe Browser: Threat Detection")
st.markdown("### Feature: Real-time Malware & Phishing Scanning")
st.info("Ensure 'server_v5.py' is running.")

query = st.text_input("Search the Secure Web", placeholder="Try searching for 'http vs https' to see warnings")
search_btn = st.button("Secure Search 🚀", type="primary")

if search_btn and query:
    st.divider()
    status = st.empty()
    bar = st.progress(0)
    
    try:
        # 1. Handshake
        status.write("1. Establishing Secure Tunnel...")
        client_kem = oqs.KeyEncapsulation(KEM_ALGO)
        public_key = client_kem.generate_keypair()
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            s.sendall(public_key)
            
            data = s.recv(10048)
            response = json.loads(data.decode())
            
            ciphertext = bytes.fromhex(response['ciphertext'])
            signature = bytes.fromhex(response['signature'])
            signer_pub_key = bytes.fromhex(response['signer_pub_key'])
            
            bar.progress(40)
            
            # 2. Authenticate
            status.write("2. Verifying Server Integrity...")
            verifier = oqs.Signature(SIG_ALGO)
            if verifier.verify(ciphertext, signature, signer_pub_key):
                
                shared_secret = client_kem.decap_secret(ciphertext)
                bar.progress(60)
                
                # 3. Send Query
                status.write("3. Encrypting Query...")
                query_bytes = query.encode()
                encrypted_query = bytes(a ^ b for a, b in zip(query_bytes, cycle(shared_secret)))
                s.sendall(encrypted_query)
                
                # 4. Receive & Decrypt Results
                status.write("4. Receiving Scanned Results...")
                
                encrypted_response = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk: break
                    encrypted_response += chunk
                    if chunk.strip().endswith(b']') or chunk.strip().endswith(b'}'): 
                         break
                
                decrypted_bytes = bytearray()
                for c_byte, k_byte in zip(encrypted_response, cycle(shared_secret)):
                    decrypted_bytes.append(c_byte ^ k_byte)
                
                bar.progress(100)
                status.empty()
                
                # --- 5. RENDER RESULTS WITH SAFETY CHECKS ---
                try:
                    results_list = json.loads(decrypted_bytes.decode('utf-8'))
                    
                    st.success(f"✅ Scan Complete. Displaying Results for '{query}'")
                    
                    for item in results_list:
                        # CHECK THE SAFETY FLAG FROM SERVER
                        is_safe = item.get('is_safe', True) # Default to True if check failed
                        reason = item.get('safety_reason', 'Unknown')
                        
                        if is_safe:
                            # SAFE SITE RENDERING
                            with st.container():
                                st.markdown(f"### 🔗 [{item['title']}]({item['href']})")
                                st.caption(f"🟢 {reason} | Source: DuckDuckGo")
                                st.write(item['body'])
                                st.markdown("---")
                        else:
                            # UNSAFE SITE RENDERING (BLOCKED)
                            with st.container():
                                st.error(f"⛔ BLOCKED: {item['title']}")
                                st.markdown(f"**Reason:** {reason}")
                                st.warning(f"The browser blocked access to: `{item['href']}`")
                                st.markdown("---")
                            
                except json.JSONDecodeError:
                    st.error("Decryption Error.")
                    
            else:
                st.error("❌ Security Alert: Server Authentication Failed!")

    except Exception as e:
        st.error(f"Error: {e}")