import oqs
import socket
import json
import base64

# --- Configuration ---
HOST = '127.0.0.1'  # Localhost
PORT = 65432        # Port to listen on
KEM_ALGORITHM = "ML-KEM-768"

def run_server():
    print(f"--- 🛡️  POST-QUANTUM SECURE SERVER STARTING ---")
    
    # 1. Initialize the KEM (Key Encapsulation Mechanism)
    # The server uses this to encapsulate secrets for clients.
    server_kem = oqs.KeyEncapsulation(KEM_ALGORITHM)
    print(f"[SERVER] KEM Initialized: {KEM_ALGORITHM}")

    # 2. Setup Network Connection
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"[SERVER] Listening for connections on {HOST}:{PORT}...")
        
        conn, addr = s.accept()
        with conn:
            print(f"[SERVER] Connection established from: {addr}")
            
            # --- HANDSHAKE STEP 1: Receive Client's Public Key ---
            # We receive the raw bytes from the client
            client_public_key = conn.recv(4096)
            print(f"[SERVER] Received Client Public Key ({len(client_public_key)} bytes)")

            # --- HANDSHAKE STEP 2: Encapsulation ---
            # The server generates the shared secret and wraps it in ciphertext
            # using the client's public key.
            ciphertext, shared_secret_server = server_kem.encap_secret(client_public_key)
            
            print(f"[SERVER] 🔐 Shared Secret Generated: {shared_secret_server.hex()[:10]}...")
            print(f"[SERVER] Sending Ciphertext ({len(ciphertext)} bytes) to client...")
            
            # Send the ciphertext back to the client
            conn.sendall(ciphertext)

            # --- SECURE COMMUNICATION TEST ---
            # Wait for a secure message from the client to prove they have the key
            encrypted_data = conn.recv(4096)
            
            # Simple XOR Decryption (For demonstration only - Real browser uses AES)
            # We use the Shared Secret to "unlock" the message
            decrypted_message = bytes(a ^ b for a, b in zip(encrypted_data, shared_secret_server))
            
            print("\n" + "="*30)
            print(f"📩 INCOMING SECURE MESSAGE:")
            print(f"'{decrypted_message.decode()}'")
            print("="*30)
            print("[SERVER] Closing connection.")

if __name__ == "__main__":
    run_server()