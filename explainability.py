def explain_decision(
    vehicles,
    waiting,
    green_times,
    ambulance_detected=False,
    ambulance_direction=None,
    original_green_times=None,
):
    """Generate rule-based explanations for four-direction traffic optimization."""

    explanations = []

    # Traffic analysis
    busiest = max(vehicles, key=vehicles.get)
    longest_wait = max(waiting, key=waiting.get)
    longest_green = max(green_times, key=green_times.get)
    shortest_green = min(green_times, key=green_times.get)

    explanations.append(
        f"{busiest} had the highest traffic density "
        f"with {vehicles[busiest]} observed vehicles."
    )

    explanations.append(
        f"{longest_wait} had the highest waiting time "
        f"of {waiting[longest_wait]} seconds."
    )

    explanations.append(
        f"{longest_green} received the longest green signal "
        f"of {green_times[longest_green]} seconds."
    )

    explanations.append(
        f"{shortest_green} received the shortest green signal "
        f"of {green_times[shortest_green]} seconds."
    )

    # Direction-wise explanation
    for direction in ["North", "East", "South", "West"]:
        explanations.append(
            f"{direction}: {vehicles[direction]} vehicles, "
            f"{waiting[direction]} seconds waiting, "
            f"{green_times[direction]} seconds green."
        )

    # Emergency vehicle explanation
    if ambulance_detected:
        direction = ambulance_direction or "unknown"

        explanations.append(
            f"An emergency vehicle was detected from {direction}."
        )

        if original_green_times and direction in original_green_times:
            before = original_green_times[direction]
            after = green_times[direction]
            increase = after - before

            explanations.append(
                f"Emergency priority increased {direction} green time "
                f"from {before} to {after} seconds "
                f"({increase:+d} seconds)."
            )
    else:
        explanations.append(
            "No emergency vehicle was detected. "
            "Normal traffic optimization was applied."
        )

    explanations.append(
        "The system uses a rule-based XAI explanation "
        "to describe its traffic signal decisions."
    )

    return explanations