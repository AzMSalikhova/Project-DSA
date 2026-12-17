from datasketch import MinHash

class LSHIndex:
    def __init__(self, profiles, band_size=4):
        self.profiles = profiles
        self.band_size = band_size
        self.signatures = {}
        self.index = {}

        for name, items in profiles.items():
            mh = MinHash(num_perm=128, seed=42)
            for item in sorted(items):
                mh.update(str(item).encode("utf-8"))
            sig = tuple(int(x) for x in mh.hashvalues)
            self.signatures[name] = sig

            for b in range(0, 128, band_size):
                key = (b, sig[b:b + band_size])
                self.index.setdefault(key, set()).add(name)

    def find_candidates(self, name):
        if name not in self.signatures:
            return []
        candidates = set()
        for b in range(0, 128, self.band_size):
            band = self.signatures[name][b:b + self.band_size]
            key = (b, band)
            if key in self.index:
                candidates.update(self.index[key])
        candidates.discard(name)
        return list(candidates)

    def jaccard(self, name1, name2):
        a = self.profiles.get(name1, set())
        b = self.profiles.get(name2, set())
        union = len(a | b)
        return len(a & b) / union if union > 0 else 0.0