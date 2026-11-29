from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

# Generate private key
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
)

# Save private key to file (encrypted with a passphrase)
with open("private_key.pem", "wb") as f:
    f.write(private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption() # Or BestAvailableEncryption(b"your_passphrase")
    ))

# Extract public key (without the PEM headers)
public_key = private_key.public_key()
public_key_der = public_key.public_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PublicFormat.SubjectPublicKeyInfo
)
import base64
print("RSA_PUBLIC_KEY:", base64.b64encode(public_key_der).decode('utf-8'))