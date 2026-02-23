import streamlit as st
import oqs
import socket
import time
import os

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGORITHM = "ML-KEM-768"

# --- Page Setup ---
st.set_page_config(page_title="PQC Secure Browser", page_icon="🛡️", layout="wide")

st.title("🛡️ Post-Quantum Cryptography (PQC) Browser Prototype")
st.markdown("### NIST Level 3 Security | Algorithm: CRYSTALS-Kyber (ML-KEM-768)")
st.divider()

# --- Sidebar: Settings ---
with st.sidebar:
    st.header("⚙️ Connection Settings")
    algo_choice = st.selectbox("Select PQC Algorithm", ["ML-KEM-768", "ML-KEM-1024", "Classic (Insecure)"])
    
    st.info("ℹ️ **Status:** This dashboard acts as the **Client (Browser)**. Ensure 'server.py' is running in your terminal!")
    
    if st.button("Reset Session"):
        st.session_state.clear()
        st.rerun()

# --- Main Logic ---

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🌐 Secure Connection Handshake")
    
    connect_btn = st.button("🔐 Initiate Quantum-Safe Handshake", type="primary")
    
    if connect_btn:
        status_text = st.empty()
        progress_bar = st.progress(0)
        
        try:
            # 1. Initialize
            status_text.text("1. Initializing Cryptographic Library...")
            client_kem = oqs.KeyEncapsulation(KEM_ALGORITHM)
            progress_bar.progress(20)
            time.sleep(0.3) # For visual effect

            # 2. Key Generation
            status_text.text(f"2. Generating {KEM_ALGORITHM} Key Pair...")
            start_gen = time.time()
            public_key = client_kem.generate_keypair()
            end_gen = time.time()
            gen_time = (end_gen - start_gen) * 1000
            
            # Store metrics
            st.session_state['gen_time'] = gen_time
            st.session_state['pub_key_size'] = len(public_key)
            
            progress_bar.progress(50)
            
            # 3. Network Connection
            status_text.text("3. Connecting to Server & Sending Public Key...")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(3) # Don't hang forever
                s.connect((HOST, PORT))
                s.sendall(public_key)
                
                # 4. Receive Ciphertext
                status_text.text("4. Receiving Encapsulated Secret...")
                ciphertext = s.recv(4096)
                st.session_state['cipher_size'] = len(ciphertext)
                progress_bar.progress(80)

                # 5. Decapsulation
                status_text.text("5. Decapsulating Shared Secret...")
                start_decap = time.time()
                shared_secret = client_kem.decap_secret(ciphertext)
                end_decap = time.time()
                decap_time = (end_decap - start_decap) * 1000
                st.session_state['decap_time'] = decap_time
                
                # 6. Secure Message Test
                secret_msg = "Hello Server! This connection is Quantum Safe."
                msg_bytes = secret_msg.encode()
                # Simple XOR Encryption
                encrypted_msg = bytes(a ^ b for a, b in zip(msg_bytes, shared_secret))
                s.sendall(encrypted_msg)

                progress_bar.progress(100)
                status_text.text("✅ Connection Secured!")
                
                st.success("Handshake Complete! Secure Tunnel Established.")
                
                # Show Secrets (Educational Purpose)
                with st.expander("🕵️ View Cryptographic Details (Debug)"):
                    st.write("**Client Public Key (First 50 bytes):**")
                    st.code(public_key.hex()[:100] + "...")
                    st.write("**Shared Session Secret (The Key):**")
                    st.code(shared_secret.hex())
                    st.write("**Encrypted Message Sent:**")
                    st.code(encrypted_msg.hex())

        except ConnectionRefusedError:
            st.error("❌ Connection Failed! Is 'server.py' running?")
        except Exception as e:
            st.error(f"An error occurred: {e}")

with col2:
    st.subheader("📊 Performance Lab")
    
    if 'gen_time' in st.session_state:
        # Display Metrics
        st.metric(label="Key Generation Time", value=f"{st.session_state['gen_time']:.2f} ms")
        st.metric(label="Decapsulation Time", value=f"{st.session_state['decap_time']:.2f} ms")
        
        st.write("### Data Overhead")
        # Simple Bar Chart
        chart_data = {
            "Item": ["Public Key", "Ciphertext"],
            "Size (Bytes)": [st.session_state['pub_key_size'], st.session_state['cipher_size']]
        }
        st.bar_chart(chart_data, x="Item", y="Size (Bytes)")
        
        st.success(f"Algorithm **{KEM_ALGORITHM}** is highly efficient for web browsing!")
    else:
        st.info("Run the handshake to view performance data.")

st.divider()
st.caption("Project by [Your Name] | Powered by Open Quantum Safe & Streamlit")