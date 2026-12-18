"""Simulator cache memory sederhana (hanya pembacaan).

Mendukung direct-mapped (ways=1) dan set associative (ways>=2) dengan
penggantian LRU, serta prefetch sederhana "next-block on miss".
Waktu (siklus) adalah ASUMSI MODEL, bukan waktu fisik perangkat keras.
"""
from collections import OrderedDict


def _is_pow2(x):
    return x > 0 and (x & (x - 1)) == 0


class Cache:
    def __init__(self, size_bytes, block_size, ways=1, prefetch=False,
                 hit_time=1, miss_penalty=100, addr_bits=32):
        for v in (size_bytes, block_size, ways):
            if not _is_pow2(v):
                raise ValueError("size, block_size, dan ways harus pangkat 2")
        if size_bytes < block_size * ways:
            raise ValueError("kapasitas terlalu kecil untuk konfigurasi ini")
        self.size_bytes = size_bytes
        self.block_size = block_size
        self.ways = ways
        self.prefetch = prefetch
        self.hit_time = hit_time
        self.miss_penalty = miss_penalty
        self.addr_bits = addr_bits
        self.num_blocks = size_bytes // block_size
        self.num_sets = self.num_blocks // ways
        # setiap set: OrderedDict {tag: flag_prefetch}; urutan = LRU -> MRU
        self.sets = [OrderedDict() for _ in range(self.num_sets)]
        self.reset_stats()

    def reset_stats(self):
        self.accesses = 0
        self.hits = 0
        self.misses = 0
        self.prefetch_fills = 0
        self.useful_prefetches = 0

    # --- pemecahan alamat ---
    def split(self, addr):
        block = addr // self.block_size
        return block // self.num_sets, block % self.num_sets  # (tag, index)

    def _insert(self, block, is_prefetch=False):
        tag, idx = block // self.num_sets, block % self.num_sets
        s = self.sets[idx]
        if tag in s:
            return
        if len(s) >= self.ways:
            s.popitem(last=False)  # buang yang paling lama tidak dipakai (LRU)
        s[tag] = is_prefetch

    def access(self, addr):
        """Akses satu alamat. Mengembalikan True jika hit, False jika miss."""
        if addr < 0 or addr >= (1 << self.addr_bits):
            raise ValueError("alamat di luar ruang memori")
        self.accesses += 1
        tag, idx = self.split(addr)
        s = self.sets[idx]
        if tag in s:
            self.hits += 1
            if s[tag]:                 # blok ini hasil prefetch dan terpakai
                self.useful_prefetches += 1
                s[tag] = False
            s.move_to_end(tag)         # jadikan MRU
            return True
        self.misses += 1
        block = addr // self.block_size
        self._insert(block)
        if self.prefetch:
            nxt = block + 1
            if nxt * self.block_size < (1 << self.addr_bits):
                self._insert(nxt, is_prefetch=True)
                self.prefetch_fills += 1
        return False

    def run(self, trace):
        for a in trace:
            self.access(a)
        return self.stats()

    # --- metrik ---
    def stats(self):
        n = self.accesses
        hit_rate = self.hits / n if n else 0.0
        miss_rate = self.misses / n if n else 0.0
        amat = self.hit_time + miss_rate * self.miss_penalty
        return {
            "accesses": n, "hits": self.hits, "misses": self.misses,
            "hit_rate": hit_rate, "miss_rate": miss_rate, "amat": amat,
            "prefetch_fills": self.prefetch_fills,
            "useful_prefetches": self.useful_prefetches,
        }

    def relative_cost(self):
        """Biaya relatif sederhana: komparator tag dan bit penyimpanan tambahan."""
        offset_bits = self.block_size.bit_length() - 1
        index_bits = self.num_sets.bit_length() - 1
        tag_bits = self.addr_bits - index_bits - offset_bits
        meta_bits = self.num_blocks * (tag_bits + 1)          # tag + valid
        if self.ways > 1:
            meta_bits += self.num_sets * (self.ways - 1)      # bit LRU (aproksimasi)
        if self.prefetch:
            meta_bits += self.num_blocks                      # flag prefetch
        return {"comparators": self.ways, "tag_bits": tag_bits,
                "metadata_bits": meta_bits}
