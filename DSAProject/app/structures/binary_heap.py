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
                break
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