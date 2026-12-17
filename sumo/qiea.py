import random

CYCLE = 60
MIN_GREEN = 10
MAX_GREEN = 50


def calculate_cost(ns_green, ns_vehicles, ew_vehicles,
                   ns_waiting, ew_waiting):

    ew_green = CYCLE - ns_green

    ns_cost = (
        ns_vehicles * (CYCLE - ns_green) / ns_green
        + ns_waiting * 0.5
    )

    ew_cost = (
        ew_vehicles * (CYCLE - ew_green) / ew_green
        + ew_waiting * 0.5
    )

    return ns_cost + ew_cost


def optimize_traffic(ns_vehicles, ew_vehicles,
                     ns_waiting, ew_waiting):

    population_size = 30
    iterations = 50
    learning_rate = 0.15

    probabilities = [0.5] * 4

    best_green = 30
    best_cost = float("inf")
    best_bits = None

    for _ in range(iterations):

        for _ in range(population_size):

            bits = [
                1 if random.random() < p else 0
                for p in probabilities
            ]

            number = int("".join(map(str, bits)), 2)

            ns_green = MIN_GREEN + round(
                number * (MAX_GREEN - MIN_GREEN) / 15
            )

            cost = calculate_cost(
                ns_green, ns_vehicles, ew_vehicles,
                ns_waiting, ew_waiting
            )

            if cost < best_cost:
                best_cost = cost
                best_green = ns_green
                best_bits = bits

        for i in range(4):
            probabilities[i] += learning_rate * (
                best_bits[i] - probabilities[i]
            )

    ew_green = CYCLE - best_green

    return best_green, ew_green, best_cost