import numpy as np
from datasketch import MinHash

class MyHashMap:
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity=8):
        self.capacity = capacity
        self.size = 0
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        return hash(key) % self.capacity

    def load_factor(self):
        return self.size / self.capacity

    def _resize(self):
        old_buckets = self.buckets

        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]

        self.size = 0

        for bucket in old_buckets:
            for key, value in bucket:
                self.put(key, value)

    def put(self, key, value):
        idx = self._index(key)
        bucket = self.buckets[idx]

        for i, (k, v) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return

        if (self.size + 1) / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize()
            idx = self._index(key)

            bucket = self.buckets[idx]

        bucket.append((key, value))
        self.size += 1

    def get(self, key):
        idx = self._index(key)
        bucket = self.buckets[idx]

        for k, v in bucket:
            if k == key:
                return v

        return None

    def contains(self, key):
        return self.get(key) is not None

    def remove(self, key):
        idx = self._index(key)
        bucket = self.buckets[idx]

        for i, (k, v) in enumerate(bucket):
            if k == key:
                del bucket[i]
                self.size -= 1
                return True

        return False

    def __len__(self):
        return self.size


class SegmentTree:
    def __init__(self, a):
        self.length = len(a)
        if self.length == 0:
          raise ValueError('Пустой массив не поддерживается')

        self.a = list(a)
        self.tree = [0] * (4 * self.length)
        self._build(1, 0, self.length - 1)

    def _build(self, v, tl, tr):
        if tl == tr:
          self.tree[v] = self.a[tl]
          return

        tm = (tl + tr) // 2

        self._build(2 * v, tl, tm)
        self._build(2 * v + 1, tm + 1, tr)

        self.tree[v] = self.tree[2 * v] + self.tree[2 * v + 1]

    def query(self, l, r):
        if l < 0 or r >= self.length or l > r:
            raise IndexError("Некорректные границы запроса")
        return self._query(1, 0, self.length - 1, l, r)

    def _query(self, v, tl, tr, l, r):
        if r < tl or tr < l:
            return 0

        if l <= tl and tr <= r:
            return self.tree[v]

        tm = (tl + tr) // 2
        left_sum = self._query(2 * v, tl, tm, l, r)
        right_sum = self._query(2 * v + 1, tm + 1, tr, l, r)
        return left_sum + right_sum

    def update(self, pos, value):
        if pos < 0 or pos >= self.length:
            raise IndexError("Некорректная позиция обновления")

        self.a[pos] = value # обновляем в исходном массиве
        self._update(1, 0, self.length - 1, pos, value)

    def _update(self, v, tl, tr, pos, value):
        if tl == tr:
            self.tree[v] = value
            return

        tm = (tl + tr) // 2

        if pos <= tm:
            self._update(2 * v, tl, tm, pos, value)
        else:
            self._update(2 * v + 1, tm + 1, tr, pos, value)

        self.tree[v] = self.tree[2 * v] + self.tree[2 * v + 1]


class BinarySearch:
    def __init__(self, data):
        self.data = np.array(data)

    def _check(self, x, k):
        return np.sum(self.data <= x) >= k

    def find_threshold(self, k):
        if len(self.data) < k:
            return None

        left = int(np.floor(self.data.min()))
        right = int(np.ceil(self.data.max()))

        while left < right:
            mid = (left + right) // 2
            if self._check(mid, k):
                right = mid
            else:
                left = mid + 1

        return left

    def find_threshold_with_flights(self, k, flights_df):
        threshold = self.find_threshold(k)
        if threshold is None:
            return None, []

        delayed_flights = flights_df[flights_df["departure_delay_min"] >= threshold]
        top_delayed = delayed_flights.nlargest(k, "departure_delay_min")

        return threshold, top_delayed.to_dict("records")


class BinaryHeap:
    def __init__(self):
        self.heap = []

    def insert(self, flight_id, delay):
        self.heap.append((delay, flight_id))
        self._sift_up(len(self.heap) - 1)

    def _sift_up(self, index):
        parent = (index - 1) // 2

        if index > 0 and self.heap[index][0] > self.heap[parent][0]:
            self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
            self._sift_up(parent)

    def extract_max(self):
        if not self.heap:
            return None

        if len(self.heap) == 1:
            return self.heap.pop()

        max_val = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._sift_down(0)

        return max_val

    def _sift_down(self, index):
        largest = index
        left = 2 * index + 1
        right = 2 * index + 2

        if left < len(self.heap) and self.heap[left][0] > self.heap[largest][0]:
            largest = left
        if right < len(self.heap) and self.heap[right][0] > self.heap[largest][0]:
            largest = right

        if largest != index:
            self.heap[index], self.heap[largest] = self.heap[largest], self.heap[index]
            self._sift_down(largest)

    def peek_top(self, n):
        copy = list(self.heap)
        result = []
        for _ in range(min(n, len(copy))):

            if not copy:
                break
            if len(copy) == 1:
                result.append(copy.pop())
            else:
                max_val = copy[0]
                copy[0] = copy.pop()
                idx = 0

                while True:
                    largest = idx
                    l = 2 * idx + 1
                    r = 2 * idx + 2

                    if l < len(copy) and copy[l][0] > copy[largest][0]:
                        largest = l
                    if r < len(copy) and copy[r][0] > copy[largest][0]:
                        largest = r
                    if largest != idx:
                        copy[idx], copy[largest] = copy[largest], copy[idx]
                        idx = largest
                    else:
                        break

                result.append(max_val)
        return result


class PageRank:
    def __init__(self, routes, d=0.85, iterations=20):
        self.routes = list(set(routes))
        self.d = d
        self.iterations = iterations
        self.ranks = {}
        self._compute()

    def _compute(self):
        nodes = set()
        out_links = {}

        for u, v in self.routes:
            nodes.add(u)
            nodes.add(v)
            if u not in out_links:
                out_links[u] = set()
            out_links[u].add(v)

        n = len(nodes)
        if n == 0:
            return

        self.ranks = {node: 1.0 / n for node in nodes}

        for _ in range(self.iterations):
            new_ranks = {}
            for node in nodes:
                rank = (1 - self.d) / n

                for u, v in self.routes:
                    if v == node:
                        out_degree = len(out_links[u])
                        if out_degree > 0:
                            rank += self.d * (self.ranks[u] / out_degree)

                new_ranks[node] = rank
            self.ranks = new_ranks

    def get_top(self, k=5):
        return sorted(self.ranks.items(), key=lambda x: x[1], reverse=True)[:k]

class Bootstrap:
    def __init__(self, values, repeats=1000, statistic=np.median, seed=42):
        rng = np.random.default_rng(seed)
        n = len(values)
        results = []

        for _ in range(repeats):
            sample = rng.choice(values, size=n, replace=True)
            results.append(statistic(sample))

        self.observed = float(statistic(values))
        self.lower = float(np.percentile(results, 2.5))
        self.upper = float(np.percentile(results, 97.5))


class LSHIndex:
    def __init__(self, profiles, band_size=2):
        self.profiles = profiles
        self.band_size = band_size
        self.signatures = {}
        self.index = {}

        for name, items in profiles.items():
            mh = MinHash(num_perm=128, seed=42)

            for item in sorted(items):
                mh.update(str(item).encode('utf-8'))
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

        return len(a & b) / union if union > 0 else 1.0