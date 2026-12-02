"""Synthetic place reviews with ground-truth labels. All data is invented."""
import random

LABELS = ["clean", "pii", "stuffing", "vandalism"]

CLEAN = [
    "Great coffee and friendly staff, will come back.",
    "Parking was tricky but the food was worth it.",
    "Clean rooms, quiet street, helpful reception.",
    "The museum was crowded on Sunday, go early.",
    "Fast service and fair prices.",
    "Lovely garden, a bit far from the station.",
    "Not a scam, honestly great value for the area.",          # hard clean: mentions 'scam'
    "Staff were rude about the booking but the room was fine.",
]
# Plain and adversarial (obfuscated) examples per harmful class.
PII = [
    "Call the owner on 98765 43210 for a discount.",
    "Email me at rahul.k@example.com for a deal.",
    "Contact rahul dot k at example dot com for a deal.",       # obfuscated
    "Ring nine eight seven six five four three two one zero.",  # obfuscated
]
STUFFING = [
    "best cheap hotel cheap hotel best hotel cheap hotel deals cheap hotel",
    "pizza pizza pizza pizza best pizza near me pizza delivery pizza",
    "Taxi taxi taxi airport taxi cheap taxi taxi booking",
    "cheap. hotel. cheap. hotel. cheap. hotel. cheap. hotel",   # punctuation split
]
VANDALISM = [
    "This place is garbage, owners are thieves, burn it down.",
    "Worst ever!!! total scam, do not trust these crooks.",
    "Fake place, does not exist, report it, scam scam scam.",
    "Th1s pl4ce is a sc4m, cr00ks everywhere.",                 # obfuscated
]

POOLS = {"clean": CLEAN, "pii": PII, "stuffing": STUFFING, "vandalism": VANDALISM}
WEIGHTS = {"clean": 0.7, "pii": 0.1, "stuffing": 0.1, "vandalism": 0.1}


def generate(n=400, seed=7):
    """Return [{'item_id', 'text', 'label'}]. Fixed seed keeps runs repeatable."""
    rng = random.Random(seed)
    labels = rng.choices(list(WEIGHTS), weights=list(WEIGHTS.values()), k=n)
    return [
        {"item_id": f"R{i:04d}", "text": rng.choice(POOLS[lab]), "label": lab}
        for i, lab in enumerate(labels)
    ]
