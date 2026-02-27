import requests
import json
import os
from Crypto.Cipher import AES
from Crypto.Hash import keccak
from Crypto.Random import get_random_bytes
from base64 import b64encode, b64decode

#  Pinata API credentials
PINATA_API_KEY = "b11191aa45e01c5b1321"
PINATA_SECRET_API_KEY = "c3e709e2e60b15fc16ec41a7dba1a0fef8dcbfa2d2f28d04c94cbfc32ab51f0a"

PINATA_BASE_URL = "https://api.pinata.cloud/pinning/pinFileToIPFS"
PINATA_GATEWAY = "https://gateway.pinata.cloud/ipfs/"

# ----------------------  ENCRYPTION ---------------------- #
def encrypt_file(file_path, key):
    """Encrypt a file using AES encryption."""
    key_hash = keccak.new(digest_bits=256)
    key_hash.update(key.encode())
    aes_key = key_hash.digest()

    cipher = AES.new(aes_key, AES.MODE_EAX)
    nonce = cipher.nonce

    with open(file_path, "rb") as f:
        data = f.read()

    ciphertext, tag = cipher.encrypt_and_digest(data)

    enc_path = file_path + ".enc"
    with open(enc_path, "wb") as f:
        f.write(nonce + tag + ciphertext)

    return enc_path


def decrypt_file(enc_path, key, output_path):
    """Decrypt a previously encrypted file."""
    key_hash = keccak.new(digest_bits=256)
    key_hash.update(key.encode())
    aes_key = key_hash.digest()

    with open(enc_path, "rb") as f:
        file_data = f.read()

    nonce = file_data[:16]
    tag = file_data[16:32]
    ciphertext = file_data[32:]

    cipher = AES.new(aes_key, AES.MODE_EAX, nonce=nonce)
    data = cipher.decrypt_and_verify(ciphertext, tag)

    with open(output_path, "wb") as f:
        f.write(data)


# ----------------------  PINATA UPLOAD ---------------------- #
def upload_to_ipfs(file_path):
    """Upload encrypted file to Pinata IPFS."""
    headers = {
        "pinata_api_key": PINATA_API_KEY,
        "pinata_secret_api_key": PINATA_SECRET_API_KEY
    }

    with open(file_path, "rb") as f:
        files = {"file": f}
        response = requests.post(PINATA_BASE_URL, files=files, headers=headers)

    if response.status_code == 200:
        ipfs_hash = response.json()["IpfsHash"]
        return ipfs_hash
    else:
        raise Exception(f"IPFS upload failed: {response.status_code} {response.text}")


# ----------------------  PINATA DOWNLOAD ---------------------- #
def download_from_ipfs(ipfs_hash, output_path):
    """Download file from IPFS using Pinata gateway."""
    url = f"{PINATA_GATEWAY}{ipfs_hash}"
    response = requests.get(url)

    if response.status_code == 200:
        with open(output_path, "wb") as f:
            f.write(response.content)
    else:
        raise Exception(f"Download failed: {response.status_code} {response.text}")


# ----------------------  HASH SECRET KEY ---------------------- #
def hash_secret(secret_key):
    """Generate a secure hash of the secret key."""
    k = keccak.new(digest_bits=256)
    k.update(secret_key.encode())
    return k.hexdigest()
