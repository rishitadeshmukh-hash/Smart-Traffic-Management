from explainability import explain_decision

data = {
    "ns_demand": 6,
    "ew_demand": 4,
    "ns_wait": 4,
    "ew_wait": 9
}

results = explain_decision(
    data,
    ns_green=34,
    ew_green=26
)

print("XAI DECISION EXPLANATION")

for result in results:
    print("-", result)