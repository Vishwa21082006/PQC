print("1. Loading Libraries...") 
import socket
import json
import wikipedia
from ddgs import DDGS
from itertools import cycle
import oqs

# --- Configuration ---
HOST = '127.0.0.1'
PORT = 65432
KEM_ALGO = "ML-KEM-768"
SIG_ALGO = "ML-DSA-44"

# --- 🖼️ IMAGE ENGINE (NEW) ---
def get_secure_images(query):
    print(f"[SERVER] 🖼️ Fetching images for: '{query}'...")
    try:
        # Fetch 4 images
        results = DDGS().images(str(query), region='us-en', safesearch='moderate', max_results=4)
        return results
    except Exception as e:
        print(f"[SERVER] Image Error: {e}")
        return []

def get_smart_definition(query):
    try:
        return wikipedia.summary(query, sentences=2, auto_suggest=True)
    except: return None

def check_url_safety(url):
    unsafe = ["malware", "phishing", "http://"]
    for u in unsafe:
        if u in url: return False, "⚠️ Unsafe"
    return True, "✅ Safe"

def get_content(query):
    print(f"[SERVER] 🔍 Processing: '{query}'...")
    
    # 1. Text Search
    try: text_results = DDGS().text(str(query), region='us-en', max_results=5)
    except: text_results = []

    # 2. Scan Text Links
    processed_text = []
    if text_results:
        for item in text_results:
            safe, reason = check_url_safety(item['href'])
            item['is_safe'] = safe
            item['safety_reason'] = reason
            processed_text.append(item)
    
    # 3. Get Definition
    definition = get_smart_definition(query)

    # 4. Get Images (NEW)
    images = get_secure_images(query)

    # 5. Bundle Everything
    response = {
        "results": processed_text,
        "definition": definition,
        "images": images  # <--- Sending images too!
    }
    return json.dumps(response)

def run_server():
    print(f"--- 🖼️ LEVEL 7 PQC SERVER (Multimedia) ---")
    
    server_kem = oqs.KeyEncapsulation(KEM_ALGO)
    server_sig = oqs.Signature(SIG_ALGO)
    signer_pub = server_sig.generate_keypair()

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
                    client_pub = conn.recv(4096)
                    if not client_pub: continue
                    
                    cipher, secret = server_kem.encap_secret(client_pub)
                    sig = server_sig.sign(cipher)

                    conn.sendall(json.dumps({
                        'ciphertext': cipher.hex(),
                        'signature': sig.hex(),
                        'signer_pub_key': signer_pub.hex()
                    }).encode())

                    # Query
                    enc_query = conn.recv(4096)
                    dec_query = bytearray()
                    for q, k in zip(enc_query, cycle(secret)): dec_query.append(q^k)
                    query = dec_query.decode().strip()
                    
                    # Get & Encrypt Content
                    resp_json = get_content(query)
                    resp_bytes = resp_json.encode('utf-8')
                    enc_resp = bytearray()
                    for c, k in zip(resp_bytes, cycle(secret)): enc_resp.append(c^k)
                    
                    conn.sendall(enc_resp)
                    print(f"[SERVER] Sent multimedia data for: {query}")
                    
            except KeyboardInterrupt: break
            except Exception: continue

if __name__ == "__main__":
    run_server()