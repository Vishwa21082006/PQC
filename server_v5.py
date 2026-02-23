print("1. Loading Python Libraries...") # DEBUG PRINT
import socket
import json
import sys
from itertools import cycle

# --- TRY IMPORTING SEARCH LIBRARY ---
try:
    print("2. Importing Search Engine (ddgs)...") # DEBUG PRINT
    from ddgs import DDGS
except ImportError:
    print("❌ ERROR: 'ddgs' library not found.")
    print("👉 Run: pip install ddgs")
    sys.exit(1)
except Exception as e:
    print(f"❌ ERROR importing library: {e}")
    sys.exit(1)

import oqs

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

# --- 🛡️ THREAT INTELLIGENCE ENGINE ---
def check_url_safety(url):
    """Analyzes a URL for potential threats."""
    unsafe_domains = ["malware.test", "phishing-example.com", "not-secure.org", "hacker.site"]
    for domain in unsafe_domains:
        if domain in url:
            return False, "🚫 Blocked: Known Malware Domain"

    if url.startswith("http://"):
        return False, "⚠️ Suspicious: Unencrypted (HTTP) Site"

    if len(url) > 150:
        return False, "⚠️ Suspicious: URL unusually long"
    
    return True, "✅ Safe"

def get_real_search_results(query):
    print(f"[SERVER] 🔍 Searching & Scanning web for: '{query}'...")
    try:
        # Fetch raw results (Force English)
        results = DDGS().text(str(query), region='us-en', safesearch='moderate', max_results=5)
        
        if not results:
            return json.dumps([{"title": "No Results", "body": "Try a different query.", "href": "#"}])

        # --- 🛡️ SAFETY SCANNING STEP ---
        processed_results = []
        for item in results:
            is_safe, threat_msg = check_url_safety(item['href'])
            item['is_safe'] = is_safe
            item['safety_reason'] = threat_msg
            processed_results.append(item)

        return json.dumps(processed_results)

    except Exception as e:
        print(f"[SERVER] Search API Error: {e}")
        return json.dumps([{"title": "Error", "body": str(e), "href": "#"}])

def run_server():
    print(f"--- 🛡️ LEVEL 5 PQC SERVER (With Threat Intelligence) ---")
    print(f"--- Press Ctrl+C to stop ---")
    
    # 1. Initialize Cryptography
    try:
        server_kem = oqs.KeyEncapsulation(KEM_ALGO)
        server_sig = oqs.Signature(SIG_ALGO)
        print(f"[SERVER] Generating Identity Keys ({SIG_ALGO})...")
        signer_public_key = server_sig.generate_keypair()
    except Exception as e:
        print(f"❌ Crypto Error: {e}")
        return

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
                    # Handshake
                    client_kem_pub = conn.recv(4096)
                    if not client_kem_pub: continue
                    
                    ciphertext, shared_secret = server_kem.encap_secret(client_kem_pub)
                    signature = server_sig.sign(ciphertext)

                    conn.sendall(json.dumps({
                        'ciphertext': ciphertext.hex(),
                        'signature': signature.hex(),
                        'signer_pub_key': signer_public_key.hex()
                    }).encode())

                    # Query Processing
                    encrypted_query = conn.recv(4096)
                    
                    decrypted_bytes = bytearray()
                    for q_byte, k_byte in zip(encrypted_query, cycle(shared_secret)):
                        decrypted_bytes.append(q_byte ^ k_byte)
                    
                    search_term = decrypted_bytes.decode().strip()
                    
                    # Search & Scan
                    results_json = get_real_search_results(search_term)
                    
                    content_bytes = results_json.encode('utf-8')
                    encrypted_content = bytearray()
                    for c_byte, k_byte in zip(content_bytes, cycle(shared_secret)):
                        encrypted_content.append(c_byte ^ k_byte)
                    
                    conn.sendall(encrypted_content)
                    print(f"[SERVER] Sent scanned results for: {search_term}")
                    
            except KeyboardInterrupt:
                print("\n[SERVER] Stopping...")
                break
            except Exception as e:
                print(f"[SERVER] Error: {e}")
                continue

# --- ENTRY POINT ---
if __name__ == "__main__":
    run_server()