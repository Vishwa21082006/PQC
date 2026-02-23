import oqs
import socket
import json
import time
from hashlib import sha512 # Used in Application Data Phase

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

def run_server():
    print(f"--- 🛡️ LEVEL 3 PQC SERVER (Dynamic Content) ---")
    
    # 1. Initialize Cryptography (Done once at startup)
    server_kem = oqs.KeyEncapsulation(KEM_ALGO)
    server_sig = oqs.Signature(SIG_ALGO)
    
    print(f"[SERVER] Generating Identity Keys ({SIG_ALGO})...")
    signer_public_key = server_sig.generate_keypair()
    
    # 2. Start Networking
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}...")
        
        while True:
            try:
                conn, addr = s.accept()
                with conn:
                    # --- PHASE 1: HANDSHAKE & KEY EXCHANGE ---
                    client_kem_pub = conn.recv(4096)
                    if not client_kem_pub: continue
                    
                    ciphertext, shared_secret = server_kem.encap_secret(client_kem_pub)
                    signature = server_sig.sign(ciphertext)

                    # Send Handshake Bundle
                    response_handshake = {
                        'ciphertext': ciphertext.hex(),
                        'signature': signature.hex(),
                        'signer_pub_key': signer_public_key.hex()
                    }
                    conn.sendall(json.dumps(response_handshake).encode())
                    print(f"[SERVER] Handshake complete with {addr}. Waiting for content request...")

                    # --- PHASE 2: APPLICATION DATA EXCHANGE ---
                    
                    # A. Receive Encrypted URL Request
                    encrypted_url_data = conn.recv(4096)
                    
                    # Decrypt the URL using the shared_secret (XOR)
                    decrypted_url_data = bytes(a ^ b for a, b in zip(encrypted_url_data, shared_secret))
                    requested_url = decrypted_url_data.decode()
                    
                    print(f"[SERVER] 🌐 Decrypted Request: {requested_url}")
                    
                    # B. Generate Dynamic Content
                    if 'bank' in requested_url:
                        content_msg = "Your PQC balance is $10,000,000. Access is granted."
                    elif 'google' in requested_url:
                        content_msg = "Secure search results loaded. Latency was excellent."
                    else:
                        content_msg = f"Secure page content for {requested_url} loaded successfully."
                        
                    # C. Encrypt and Send Response
                    content_bytes = content_msg.encode()
                    encrypted_content = bytes(a ^ b for a, b in zip(content_bytes, shared_secret))
                    
                    conn.sendall(encrypted_content)
                    print(f"[SERVER] Sent encrypted response ({len(content_msg)} bytes). Session closed.")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                # print(f"[SERVER] Error in loop: {e}") # Suppress minor errors for cleaner demo
                continue

if __name__ == "__main__":
    run_server()