import hashlib
import json
import time


def compute_merkle_root(transactions):
    """(Extension) Compute the Merkle root hash of a list of transactions."""
    if not transactions:
        return hashlib.sha256(b"").hexdigest()
    hashes = [
        hashlib.sha256(json.dumps(tx, sort_keys=True).encode()).hexdigest()
        for tx in transactions
    ]
    while len(hashes) > 1:
        if len(hashes) % 2 != 0:
            hashes.append(hashes[-1])
        next_level = []
        for i in range(0, len(hashes), 2):
            combined = (hashes[i] + hashes[i + 1]).encode()
            next_level.append(hashlib.sha256(combined).hexdigest())
        hashes = next_level
    return hashes[0]


class Block:
    def __init__(self, index, data, previous_hash=""):
        self.index = index
        self.timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        self.data = data
        self.previous_hash = previous_hash
        self.merkle_root = compute_merkle_root(data if isinstance(data, list) else [data])
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = (
            f"{self.index}"
            f"{self.previous_hash}"
            f"{self.timestamp}"
            f"{json.dumps(self.data, sort_keys=True)}"
            f"{self.merkle_root}"
            f"{self.nonce}"
        ).encode()
        return hashlib.sha256(block_string).hexdigest()

    def mine_block(self, difficulty):
        target = "0" * difficulty
        while not self.hash.startswith(target):
            self.nonce += 1
            self.hash = self.calculate_hash()


class Blockchain:
    def __init__(self, difficulty=3):
        self.difficulty = difficulty
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        genesis = Block(0, [{"note": "Genesis Block - Cooperative Deliveries"}], "0")
        genesis.mine_block(self.difficulty)
        return genesis

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        new_block = Block(len(self.chain), data, self.get_latest_block().hash)
        new_block.mine_block(self.difficulty)
        self.chain.append(new_block)

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.calculate_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True


if __name__ == "__main__":
    print("=== 1. Building Cooperative Deliveries Mini-Blockchain (Difficulty 3) ===")
    coop_chain = Blockchain(difficulty=3)

    coop_chain.add_block([
        {"farmer": "Uwimana Jean", "crop": "Arabica Coffee", "kg": 120, "coop": "Kigali Coffee Coop"},
        {"farmer": "Mukamana Grace", "crop": "Arabica Coffee", "kg": 85, "coop": "Kigali Coffee Coop"},
    ])
    coop_chain.add_block([
        {"farmer": "Habimana Eric", "crop": "Green Tea Leaf", "kg": 210, "coop": "Nyabihu Tea Coop"},
        {"farmer": "Nyiraneza Alice", "crop": "Green Tea Leaf", "kg": 150, "coop": "Nyabihu Tea Coop"},
    ])
    coop_chain.add_block([
        {"farmer": "Niyonsenga Paul", "crop": "Maize", "kg": 300, "coop": "Rwamagana Grain Coop"},
        {"farmer": "Ingabire Claire", "crop": "Beans", "kg": 180, "coop": "Rwamagana Grain Coop"},
    ])

    for b in coop_chain.chain:
        print(
            f"Block {b.index} | Nonce: {b.nonce} | Merkle: {b.merkle_root[:14]}... "
            f"| Prev: {b.previous_hash[:14]}... | Hash: {b.hash[:14]}..."
        )

    print("Is chain valid? ->", coop_chain.is_chain_valid())

    print("\n=== 2. Tamper Test on Block 2 ===")
    coop_chain.chain[2].data[0]["kg"] = 9999
    print("Is chain valid after changing Block 2 data? ->", coop_chain.is_chain_valid())

    coop_chain.chain[2].merkle_root = compute_merkle_root(coop_chain.chain[2].data)
    coop_chain.chain[2].hash = coop_chain.chain[2].calculate_hash()
    print("Is chain valid after recalculating Block 2 hash only? ->", coop_chain.is_chain_valid())

    print("\n=== 3. Proof-of-Work Mining Benchmark (Difficulty 3, 4, 5) ===")
    for diff in [3, 4, 5]:
        times = []
        for run in range(3):
            test_block = Block(1, [{"farmer": "Sample", "kg": 100 + run}], "00001234abcd")
            start = time.perf_counter()
            test_block.mine_block(diff)
            times.append(time.perf_counter() - start)
        print(f"Difficulty {diff}: Runs = {[round(t, 4) for t in times]}s | Average = {sum(times)/3:.4f}s")
