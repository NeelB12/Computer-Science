import tkinter as tk
from tkinter import ttk
import random
import statistics


NUMBER_OF_POLICIES = 1000
NUMBER_OF_SIMULATIONS = 500


def create_policy():
    age = random.randint(18, 80)
    experience = random.randint(0, min(age - 17, 40))

    return {
        "age": age,
        "experience": experience,
        "mileage": random.randint(3000, 30000),
        "past_claims": random.randint(0, 4),
        "vehicle_value": random.randint(3000, 60000),
        "risk_group": random.randint(1, 50)
    }


def claim_probability(policy, weights):
    age_risk = max(0, min(1, (30 - policy["age"]) / 12))
    experience_risk = max(0, min(1, (8 - policy["experience"]) / 8))
    mileage_risk = max(0, min(1, (policy["mileage"] - 6000) / 24000))
    claims_risk = policy["past_claims"] / 4
    value_risk = max(0, min(1, (policy["vehicle_value"] - 8000) / 52000))
    group_risk = (policy["risk_group"] - 1) / 49

    risk_score = (
        age_risk * weights["Age"]
        + experience_risk * weights["Experience"]
        + mileage_risk * weights["Mileage"]
        + claims_risk * weights["Past claims"]
        + value_risk * weights["Vehicle value"]
        + group_risk * weights["Risk group"]
    )

    probability = 0.08 * (1 + risk_score)
    return max(0.01, min(0.75, probability))


def simulate(policies, weights):
    total_loss = 0

    for policy in policies:
        probability = claim_probability(policy, weights)

        if random.random() < probability:
            claim_cost = policy["vehicle_value"] * random.uniform(0.10, 0.70)
            total_loss += claim_cost

    return total_loss


def run_simulation():
    run_button.config(state="disabled")
    window.update()

    weights = {}

    for name, slider in sliders.items():
        weights[name] = slider.get()

    policies = []

    for _ in range(NUMBER_OF_POLICIES):
        policies.append(create_policy())

    losses = []

    for _ in range(NUMBER_OF_SIMULATIONS):
        losses.append(simulate(policies, weights))

    average_loss = statistics.mean(losses)
    losses.sort()

    loss_95 = losses[int(NUMBER_OF_SIMULATIONS * 0.95)]

    average_probability = statistics.mean(
        claim_probability(policy, weights)
        for policy in policies
    )

    results_text = (
        "Simulation complete\n\n"
        f"Policies modelled: {NUMBER_OF_POLICIES:,}\n"
        f"Monte Carlo simulations: {NUMBER_OF_SIMULATIONS:,}\n"
        f"Average claim probability: {average_probability * 100:.2f}%\n"
        f"Average portfolio loss: £{average_loss:,.2f}\n"
        f"95% loss estimate: £{loss_95:,.2f}\n\n"
        "Move the sliders and run again to see how assumptions "
        "change the estimated insurance risk."
    )

    results_label.config(text=results_text)
    run_button.config(state="normal")


# Create the application window
window = tk.Tk()
window.title("Insurance Risk Monte Carlo Model")
window.geometry("650x650")
window.resizable(False, False)

title_label = tk.Label(
    window,
    text="Insurance Risk Model",
    font=("Arial", 20, "bold")
)
title_label.pack(pady=(20, 5))

description_label = tk.Label(
    window,
    text="Adjust the weighting of each risk factor, then run the simulation.",
    font=("Arial", 11)
)
description_label.pack(pady=(0, 15))

sliders_frame = tk.Frame(window)
sliders_frame.pack(padx=40, fill="x")

default_weights = {
    "Age": 0.45,
    "Experience": 0.40,
    "Mileage": 0.35,
    "Past claims": 0.65,
    "Vehicle value": 0.20,
    "Risk group": 0.50
}

sliders = {}

for name, default_value in default_weights.items():
    row = tk.Frame(sliders_frame)
    row.pack(fill="x", pady=7)

    label = tk.Label(
        row,
        text=name,
        width=16,
        anchor="w",
        font=("Arial", 11)
    )
    label.pack(side="left")

    slider = tk.Scale(
        row,
        from_=0,
        to=1,
        resolution=0.05,
        orient="horizontal",
        length=330
    )
    slider.set(default_value)
    slider.pack(side="left")

    sliders[name] = slider

run_button = ttk.Button(
    window,
    text="Run Simulation",
    command=run_simulation
)
run_button.pack(pady=20)

results_label = tk.Label(
    window,
    text="Choose your risk weights and click Run Simulation.",
    justify="left",
    font=("Arial", 12),
    bg="#f4f4f4",
    padx=20,
    pady=20,
    width=58,
    height=10,
    anchor="nw"
)
results_label.pack(padx=30, pady=10)

window.mainloop()
