import numpy as np

class QIGAEngine:
    def __init__(self, graph, pop_size=20, delta_theta=0.03 * 3.14159):
        self.graph = graph
        self.tls_ids = list(graph.nodes())
        self.num_genes = max(1, len(self.tls_ids))
        self.pop_size = pop_size
        self.delta_theta = delta_theta
        
        # Initialize quantum Q-bit probabilities (0.5 for superposed state)
        self.q_bits = np.full((self.pop_size, self.num_genes), 0.5)

    def _evaluate_chromosome(self, split_ratios):
        # Calculates theoretical network delay using Webster's Traffic Delay Model
        total_delay = 0.0
        CYCLE_LENGTH = 90.0

        for idx, tls_id in enumerate(self.tls_ids):
            node_data = self.graph.nodes[tls_id]
            queue = node_data.get('queue_length', 0)
            lanes = max(1, node_data.get('num_lanes', 2))
            
            # Green ratio allocation (lambda)
            g_ratio = max(0.15, min(0.70, split_ratios[idx]))
            
            # Estimate saturation capacity (vph) based on lane count
            capacity = lanes * 1800.0 / 3600.0  # vehicles per second
            arrival_rate = max(0.01, queue / 30.0) # arrival rate per second
            
            x = min(0.95, arrival_rate / max(0.01, (capacity * g_ratio))) # Saturation degree

            # Webster's Delay Formula: d = [C*(1 - lambda)^2 / (2*(1 - lambda*x))] + [x^2 / (2*q*(1 - x))]
            uniform_delay = (CYCLE_LENGTH * ((1.0 - g_ratio) ** 2)) / (2.0 * max(0.01, (1.0 - g_ratio * x)))
            random_delay = (x ** 2) / (2.0 * max(0.01, arrival_rate) * max(0.01, (1.0 - x)))
            
            junction_delay = (uniform_delay + random_delay) * (queue + 1)
            total_delay += junction_delay

        return total_delay

    def run_optimization(self, generations=20):
        best_plan = {}
        best_fitness = float('inf')
        
        for gen in range(generations):
            # Observe classical states from Q-bit probabilities
            rand_matrix = np.random.rand(self.pop_size, self.num_genes)
            binary_pop = (rand_matrix < self.q_bits).astype(int)
            
            # Map binary strings to continuous split ratios [0.2, 0.8]
            split_pop = 0.2 + (binary_pop * 0.6)

            for i in range(self.pop_size):
                splits = split_pop[i]
                delay = self._evaluate_chromosome(splits)

                if delay < best_fitness:
                    best_fitness = delay
                    best_plan = {tls_id: float(splits[idx]) for idx, tls_id in enumerate(self.tls_ids)}

            # Update Q-gate rotation angles towards best solution
            for i in range(self.pop_size):
                for j in range(self.num_genes):
                    target_bit = 1 if best_plan.get(self.tls_ids[j], 0.5) > 0.5 else 0
                    if binary_pop[i, j] != target_bit:
                        sign = -1 if binary_pop[i, j] > target_bit else 1
                        self.q_bits[i, j] = np.clip(self.q_bits[i, j] + sign * self.delta_theta, 0.01, 0.99)

        return best_fitness, best_plan, None