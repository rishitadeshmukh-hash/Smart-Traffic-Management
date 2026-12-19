import random

CYCLE = 60
YELLOW = 3
ALL_RED = 1
GREEN_TIME = CYCLE - 4 * (YELLOW + ALL_RED)

def optimize_traffic(vehicles, waiting):
    directions = ["North", "South", "East", "West"]

    weights = [
        max(1, vehicles[d] + waiting[d] * 0.5)
        for d in directions
    ]

    total = sum(weights)
    greens = [
        max(5, round(GREEN_TIME * w / total))
        for w in weights
    ]

    while sum(greens) > GREEN_TIME:
        i = greens.index(max(greens))
        if greens[i] > 5:
            greens[i] -= 1

    while sum(greens) < GREEN_TIME:
        i = weights.index(max(weights))
        greens[i] += 1

    return dict(zip(directions, greens))