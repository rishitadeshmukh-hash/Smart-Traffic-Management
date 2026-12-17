def calculate_traffic(ns_vehicles, ew_vehicles,
                      ns_wait, ew_wait):

    return {
        "ns_demand": ns_vehicles,
        "ew_demand": ew_vehicles,
        "ns_wait": ns_wait,
        "ew_wait": ew_wait
    }


def calculate_cost(data, ns_green, cycle=60,
                   emergency=None):

    ew_green = cycle - ns_green

    # Estimated traffic delay cost
    ns_cost = (
        data["ns_demand"] *
        (cycle - ns_green) / ns_green
    )

    ew_cost = (
        data["ew_demand"] *
        (cycle - ew_green) / ew_green
    )

    # Give importance to existing waiting time
    ns_cost += data["ns_wait"] * 0.5
    ew_cost += data["ew_wait"] * 0.5

    total_cost = ns_cost + ew_cost

    # Emergency vehicle priority penalty
    if emergency == "NS" and ns_green < 35:
        total_cost += 500

    elif emergency == "EW" and ew_green < 35:
        total_cost += 500

    return total_cost