from collections import defaultdict

class PageRank:
    def __init__(self, routes, d=0.85, iterations=20):
        self.routes = list(set(routes))
        self.d = d
        self.iterations = iterations
        self.ranks = {}
        self._compute()

    def _compute(self):
        nodes = set()
        out_links = defaultdict(set)
        for u, v in self.routes:
            nodes.add(u)
            nodes.add(v)
            out_links[u].add(v)

        n = len(nodes)
        if n == 0:
            return

        self.ranks = {node: 1.0 / n for node in nodes}

        for _ in range(self.iterations):
            new_ranks = {}
            for node in nodes:
                rank = (1 - self.d) / n
                for u in nodes:
                    if node in out_links[u]:
                        out_deg = len(out_links[u])
                        if out_deg:
                            rank += self.d * (self.ranks[u] / out_deg)
                new_ranks[node] = rank
            self.ranks = new_ranks

    def get_top(self, k=5):
        return sorted(self.ranks.items(), key=lambda x: x[1], reverse=True)[:k]
