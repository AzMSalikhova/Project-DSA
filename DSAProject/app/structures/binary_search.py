import numpy as np

class BinarySearch:
    def __init__(self, data):
        self.data = np.asarray(data, dtype=float)

    def _check(self, x, k):
        return np.sum(self.data >= x) >= k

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