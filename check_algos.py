import oqs

print("✅ Enabled Key Exchange (KEM) Mechanisms:")
print(oqs.get_enabled_kem_mechanisms())
print("\n✅ Enabled Signature (SIG) Mechanisms:")
print(oqs.get_enabled_sig_mechanisms())