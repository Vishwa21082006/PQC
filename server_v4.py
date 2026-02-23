import oqs
import socket
import json
from ddgs import DDGS  # <--- FIXED IMPORT (matches 'pip install ddgs')
from itertools import cycle

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

def get_real_search_results(query):
    print(f"[DEBUG] Actual Query sent to DDG: '{query}'") 
    try:
        # Force US-English results
        # We use the DDGS() class directly with the new library
        results = DDGS().text(str(query), region='us-en', safesearch='moderate', max_results=4)
        
        if not results:
            return json.dumps([{"title": "No Results", "body": "Try a different query.", "href": "#"}])
        return json.dumps(results)
        
    except Exception as e:
        print(f"[SERVER] Search API Error: {e}")
        return json.dumps([{"title": "Search Error", "body": f"Could not fetch results: {str(e)}", "href": "#"}])

def run_server():
    print(f"--- 🛡️ LEVEL 4 PQC SERVER (Real Search Engine) ---")
    print(f"--- Press Ctrl+C to stop ---")
    
    # 1. Initialize Cryptography
    server_kem = oqs.KeyEncapsulation(KEM_ALGO)
    server_sig = oqs.Signature(SIG_ALGO)
    
    print(f"[SERVER] Generating Server Identity Keys ({SIG_ALGO})...")
    signer_public_key = server_sig.generate_keypair()
    
    # 2. Start Networking
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}...")
        
        while True:
            try:
                conn, addr = s.accept()
                with conn:
                    # 1. Handshake
                    client_kem_pub = conn.recv(4096)
                    if not client_kem_pub: continue
                    
                    ciphertext, shared_secret = server_kem.encap_secret(client_kem_pub)
                    signature = server_sig.sign(ciphertext)

                    conn.sendall(json.dumps({
                        'ciphertext': ciphertext.hex(),
                        'signature': signature.hex(),
                        'signer_pub_key': signer_public_key.hex()
                    }).encode())

                    # 2. Receive Query
                    encrypted_query = conn.recv(4096)
                    
                    # 3. Decrypt Query (Cycle Key)
                    decrypted_bytes = bytearray()
                    for q_byte, k_byte in zip(encrypted_query, cycle(shared_secret)):
                        decrypted_bytes.append(q_byte ^ k_byte)
                    
                    search_term = decrypted_bytes.decode().strip()
                    
                    # 4. Search & Respond
                    results_json = get_real_search_results(search_term)
                    
                    # Encrypt Response (Cycle Key)
                    content_bytes = results_json.encode('utf-8')
                    encrypted_content = bytearray()
                    for c_byte, k_byte in zip(content_bytes, cycle(shared_secret)):
                        encrypted_content.append(c_byte ^ k_byte)
                    
                    conn.sendall(encrypted_content)
                    print(f"[SERVER] Sent encrypted results for: {search_term}")
                    
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"[SERVER] Connection Error: {e}")
                continue

if __name__ == "__main__":
    run_server()