def explain_decision(data, ns_green, ew_green, emergency=None):

    explanations = []

    ns_demand = data["ns_demand"]
    ew_demand = data["ew_demand"]

    ns_wait = data["ns_wait"]
    ew_wait = data["ew_wait"]

    # Explain vehicle demand
    if ns_demand > ew_demand:
        explanations.append(
            "North-South received more green time because "
            "it had higher vehicle demand."
        )

    elif ew_demand > ns_demand:
        explanations.append(
            "East-West received more green time because "
            "it had higher vehicle demand."
        )

    else:
        explanations.append(
            "Both directions had equal vehicle demand."
        )

    # Explain waiting time
    if ns_wait > ew_wait:
        explanations.append(
            "North-South had a higher waiting time."
        )

    elif ew_wait > ns_wait:
        explanations.append(
            "East-West had a higher waiting time."
        )

    else:
        explanations.append(
            "Both directions had equal waiting time."
        )

    # Emergency priority explanation
    if emergency == "NS":
        explanations.append(
            "Emergency vehicle detected on North-South."
        )

    elif emergency == "EW":
        explanations.append(
            "Emergency vehicle detected on East-West."
        )

    else:
        explanations.append(
            "No emergency vehicle priority was active "
            "during this optimization."
        )

    # QIEA decision
    explanations.append(
        f"QIEA selected {ns_green} seconds for North-South."
    )

    explanations.append(
        f"QIEA selected {ew_green} seconds for East-West."
    )

    explanations.append(
        "The timings were selected using the estimated "
        "traffic cost function."
    )

    return explanations
