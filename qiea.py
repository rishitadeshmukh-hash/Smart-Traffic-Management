import random
from traffic_model import calculate_cost


def optimize_traffic(data, emergency=None):

    cycle = 60
    population_size = 30
    iterations = 50
    learning_rate = 0.15

    # Four probability values represent four bits
    probabilities = [0.5, 0.5, 0.5, 0.5]

    best_green = 30
    best_cost = float("inf")

    for _ in range(iterations):

        candidates = []

        for _ in range(population_size):

            bits = [
                1 if random.random() < p else 0
                for p in probabilities
            ]

            # Convert 4-bit solution to green timing
            number = int("".join(map(str, bits)), 2)

            ns_green = 10 + round(number * 40 / 15)

            cost = calculate_cost(
                data, ns_green, cycle, emergency
            )

            candidates.append((cost, bits, ns_green))

            if cost < best_cost:
                best_cost = cost
                best_green = ns_green

        # Find best candidate in this generation
        candidates.sort(key=lambda x: x[0])
        best_bits = candidates[0][1]

        # Update probability values toward best solution
        for i in range(4):
            target = best_bits[i]
            probabilities[i] += learning_rate * (
                target - probabilities[i]
            )

    return best_green, cycle - best_green, best_cost