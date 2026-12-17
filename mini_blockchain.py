import hashlib
import json
import time


class Block:
    def __init__(self, index, timestamp, data, previous_hash=""):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True).encode()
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
        genesis = Block(0, "2026-12-17 15:00:00", "Genesis Block - SJITC Lab", "0")
        genesis.mine_block(self.difficulty)
        return genesis

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        new_block = Block(len(self.chain), time.strftime("%Y-%m-%d %H:%M:%S"), data, self.get_latest_block().hash)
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
    print("=== 1. Building Mini-Blockchain (Difficulty 3) ===")
    bc = Blockchain(difficulty=3)
    bc.add_block("Tx1: Alice pays Bob 50 RWF")
    bc.add_block("Tx2: Bob pays Claire 20 RWF")
    bc.add_block("Tx3: Claire pays David 10 RWF")

    for block in bc.chain:
        print(f"Block {block.index} | Nonce: {block.nonce} | Prev: {block.previous_hash[:16]}... | Hash: {block.hash[:16]}... | Data: {block.data}")

    print("Chain valid before tamper:", bc.is_chain_valid())

    print("\n=== 2. Tamper Test on Block 2 ===")
    bc.chain[2].data = "Tx2: Bob pays Claire 9999 RWF (TAMPERED)"
    print("Chain valid after modifying Block 2 data:", bc.is_chain_valid())
    bc.chain[2].hash = bc.chain[2].calculate_hash()
    print("Chain valid after re-hashing Block 2 only:", bc.is_chain_valid())

    print("\n=== 3. Mining Benchmark (Difficulty 3 to 5) ===")
    for diff in [3, 4, 5]:
        times = []
        for run in range(3):
            b = Block(1, time.strftime("%Y-%m-%d %H:%M:%S"), f"Test block diff {diff}", "0000abc")
            start = time.perf_counter()
            b.mine_block(diff)
            times.append(time.perf_counter() - start)
        print(f"Difficulty {diff}: Runs = {[round(t, 4) for t in times]} | Avg = {sum(times)/3:.4f}s")
