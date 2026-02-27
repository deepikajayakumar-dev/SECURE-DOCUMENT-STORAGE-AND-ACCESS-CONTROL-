import json
import time
import os
from Crypto.Hash import keccak

class Blockchain:
    def __init__(self):
        # Ensure storage directory exists
        os.makedirs("data", exist_ok=True)
        self.file_path = "data/chain.json"
        self.chain = self.load_chain()

    # ----------------------   BLOCKCHAIN ---------------------- #
    def load_chain(self):
        """Load blockchain from file or create a genesis block."""
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                pass

        
        genesis_block = {
            "index": 1,
            "timestamp": time.strftime("%d %B %Y, %I:%M:%S %p", time.localtime()),
            "proof": 1,
            "previous_hash": "0",
            "sender": "Genesis",
            "receiver": "Network",
            "file_hash": "N/A",
            "secret_key_hash": "N/A"
        }

        self.chain = [genesis_block]
        self.save_chain()
        return self.chain

   
    def save_chain(self):
        """Save the blockchain to disk as JSON."""
        with open(self.file_path, "w") as f:
            json.dump(self.chain, f, indent=4)

    # ---------------------- CREATE NEW BLOCK ---------------------- #
    def create_block(self, proof, previous_hash, sender, receiver, file_hash, secret_key_hash):
        """Create a new block with all metadata and add it to the chain."""
        block = {
            "index": len(self.chain) + 1,
            "timestamp": time.strftime("%d %B %Y, %I:%M:%S %p", time.localtime()),
            "proof": proof,
            "previous_hash": previous_hash,
            "sender": sender,
            "receiver": receiver,
            "file_hash": file_hash,
            "secret_key_hash": secret_key_hash
        }
        self.chain.append(block)
        self.save_chain()
        return block

    # ----------------------  GET LAST BLOCK ---------------------- #
    def get_previous_block(self):
        return self.chain[-1]

    # ----------------------  PROOF OF WORK ---------------------- #
    def proof_of_work(self, previous_proof):
        """Simple proof of work algorithm."""
        new_proof = 1
        while True:
            k = keccak.new(digest_bits=256)
            k.update(str(new_proof ** 2 - previous_proof ** 2).encode())
            hash_value = k.hexdigest()
            if hash_value[:4] == "0000":
                return new_proof
            new_proof += 1

    # ----------------------  BLOCK HASH ---------------------- #
    def hash(self, block):
        """Generate a unique hash for each block."""
        encoded_block = json.dumps(block, sort_keys=True).encode()
        k = keccak.new(digest_bits=256)
        k.update(encoded_block)
        return k.hexdigest()

    # ----------------------  ADD FILE RECORD ---------------------- #
    def add_file_record(self, sender, receiver, file_hash, secret_key_hash):
        """Add a new transaction (file upload) to the blockchain."""
        prev_block = self.get_previous_block()
        prev_proof = prev_block["proof"]
        proof = self.proof_of_work(prev_proof)
        prev_hash = self.hash(prev_block)

        new_block = self.create_block(
            proof=proof,
            previous_hash=prev_hash,
            sender=sender,
            receiver=receiver,
            file_hash=file_hash,
            secret_key_hash=secret_key_hash
        )
        return new_block
