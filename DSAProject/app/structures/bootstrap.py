import numpy as np

class Bootstrap:
    def __init__(self, values, repeats=1000, statistic=np.median, seed=42):
        rng = np.random.default_rng(seed)
        results = []

        n = len(values)

        for _ in range(repeats):
            sample = rng.choice(values, size=n, replace=True)
            results.append(statistic(sample))

        self.observed = float(statistic(values))
        self.mean = self.observed
        self.lower = float(np.percentile(results, 2.5))
        self.upper = float(np.percentile(results, 97.5))