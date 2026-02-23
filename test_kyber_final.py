import oqs
import os

# 1. Define the Kyber Algorithm
KEM_ALGORITHM = "ML-KEM-768"

def test_kyber_functionality():
    try:
        # Instantiate the Key Encapsulation Mechanism (KEM) object
        # This object will store the keys internally
        client = oqs.KeyEncapsulation(KEM_ALGORITHM)
        
        print(f"✅ Successfully initialized {KEM_ALGORITHM}.")
        print(f"   Kyber Public Key Size: {client.details['length_public_key']} bytes")
        print("-" * 30)

        # --- 1. Key Generation ---
        # The function returns ONLY the public key.
        # The SECRET key is stored securely inside the 'client' object.
        public_key = client.generate_keypair()
        print("1. Client generated keys (Secret key stored in memory).")

        # --- 2. Encapsulation (Simulating the Server) ---
        # The server uses the public key to create a shared secret and ciphertext.
        # It creates a temporary/new object just for encapsulation (stateless).
        server = oqs.KeyEncapsulation(KEM_ALGORITHM)
        ciphertext, shared_secret_server = server.encap_secret(public_key)
        print("2. Server encapsulated shared secret (Ciphertext created).")

        # --- 3. Decapsulation (Back to Client) ---
        # The client uses its stored secret key to decrypt the ciphertext.
        # note: we pass ONLY the ciphertext. It uses self.secret_key automatically.
        shared_secret_client = client.decap_secret(ciphertext)
        print("3. Client decapsulated the ciphertext.")

        # 4. Final Verification
        if shared_secret_client == shared_secret_server:
            print("\n🎉 SUCCESS: PQC Keys Exchanged Successfully!")
            print(f"   Shared Secret: {shared_secret_client.hex()[:20]}... (First 20 chars)")
        else:
            print("\n❌ FAILURE: Secrets do not match.")

    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    test_kyber_functionality()