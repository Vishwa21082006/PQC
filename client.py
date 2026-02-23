import oqs
import socket
import time

# --- Configuration ---
HOST = '127.0.0.1'  # The Server's IP
PORT = 65432        # The Server's Port
KEM_ALGORITHM = "ML-KEM-768"

def run_client():
    print(f"--- 🌐 PQC BROWSER CLIENT STARTING ---")

    # 1. Initialize KEM
    client_kem = oqs.KeyEncapsulation(KEM_ALGORITHM)
    
    # 2. Generate Client Keys (Public & Secret)
    # The SECRET key is stored securely inside 'client_kem' automatically.
    print(f"[CLIENT] Generating {KEM_ALGORITHM} keys...")
    start_time = time.time()
    
    public_key = client_kem.generate_keypair()
    
    gen_time = (time.time() - start_time) * 1000
    print(f"[CLIENT] Keys generated in {gen_time:.2f} ms.")

    # 3. Connect to Server
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        print(f"[CLIENT] Connecting to {HOST}:{PORT}...")
        s.connect((HOST, PORT))
        
        # --- HANDSHAKE STEP 1: Send Public Key ---
        print(f"[CLIENT] Sending Public Key ({len(public_key)} bytes)...")
        s.sendall(public_key)

        # --- HANDSHAKE STEP 2: Receive Ciphertext ---
        ciphertext = s.recv(4096)
        print(f"[CLIENT] Received Ciphertext ({len(ciphertext)} bytes).")

        # --- HANDSHAKE STEP 3: Decapsulation ---
        # We use our stored secret key to unlock the ciphertext
        print(f"[CLIENT] Decapsulating shared secret...")
        decap_start = time.time()
        
        shared_secret_client = client_kem.decap_secret(ciphertext)
        
        decap_time = (time.time() - decap_start) * 1000
        print(f"[CLIENT] Decapsulation complete in {decap_time:.2f} ms.")
        print(f"[CLIENT] 🔐 Shared Secret: {shared_secret_client.hex()[:10]}...")

        # --- SEND SECURE MESSAGE ---
        secret_message = "Hello! This is a Quantum-Safe Message."
        print(f"\n[CLIENT] Encrypting message: '{secret_message}'")
        
        # Simple XOR Encryption (matches Server logic)
        message_bytes = secret_message.encode()
        encrypted_message = bytes(a ^ b for a, b in zip(message_bytes, shared_secret_client))
        
        s.sendall(encrypted_message)
        print("[CLIENT] Message sent! Handshake complete.")

if __name__ == "__main__":
    run_client()