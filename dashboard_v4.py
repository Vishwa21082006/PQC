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

st.set_page_config(page_title="PQC Search Engine", layout="wide", page_icon="🔍")

st.title("🔍 PQC Secure Search Engine")
st.markdown("### Powered by DuckDuckGo API + Post-Quantum Cryptography")
st.info("Ensure 'server_v4.py' is running.")

# --- Search Input ---
query = st.text_input("Search the Quantum Web", placeholder="e.g., Latest Quantum Computer News")
search_btn = st.button("Secure Search 🚀", type="primary")

if search_btn and query:
    st.divider()
    status = st.empty()
    bar = st.progress(0)
    
    try:
        # 1. Handshake
        status.write("1. Establishing Secure PQC Tunnel...")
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
                
                # 3. Decapsulate Key
                shared_secret = client_kem.decap_secret(ciphertext)
                bar.progress(60)
                
                # 4. Send Encrypted Query
                status.write("3. Encrypting & Sending Query...")
                query_bytes = query.encode()
                encrypted_query = bytes(a ^ b for a, b in zip(query_bytes, shared_secret))
                s.sendall(encrypted_query)
                
                # 5. Receive Encrypted Results
                status.write("4. Fetching Real Results...")
                
                # Receive in chunks (Real HTML is large)
                encrypted_response = b""
                while True:
                    chunk = s.recv(4096)
                    if not chunk: break
                    encrypted_response += chunk
                    # Break if we have valid JSON ending (Simple check for demo)
                    if chunk.strip().endswith(b']') or chunk.strip().endswith(b'}'): 
                         break
                
                # 6. Decrypt Response
                # Repeating XOR decryption for longer content
                decrypted_bytes = bytearray()
                for i in range(len(encrypted_response)):
                    decrypted_bytes.append(encrypted_response[i] ^ shared_secret[i % len(shared_secret)])
                
                bar.progress(100)
                status.empty() # Clear status text
                
                # --- RENDER RESULTS ---
                try:
                    results_list = json.loads(decrypted_bytes.decode('utf-8'))
                    
                    st.success(f"✅ {len(results_list)} Secure Results Found for '{query}'")
                    
                    for item in results_list:
                        with st.container():
                            st.markdown(f"### 🔗 [{item['title']}]({item['href']})")
                            st.write(item['body'])
                            st.markdown("---")
                            
                except json.JSONDecodeError:
                    st.error("Decryption Error: The data stream was corrupted or the key mismatch occurred.")
                    st.text(decrypted_bytes.decode('utf-8', errors='ignore'))
                    
            else:
                st.error("❌ Security Alert: Server Authentication Failed!")

    except Exception as e:
        st.error(f"Error: {e}")