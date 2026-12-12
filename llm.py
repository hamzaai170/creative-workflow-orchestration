"""Model layer.

The demo runs offline with a deterministic stand-in so anyone can run it without
API keys. To use a real model, replace `ask` with a call to your provider and
keep the same signature.
"""
import random

STYLES = ["soft natural light", "high-contrast studio light", "muted earth palette",
          "bold flat colour", "film-grain texture", "clean minimal layout"]
ANGLES = ["close-up", "wide establishing shot", "overhead view", "eye-level portrait"]


def ask(task: str, text: str, seed: int = 0, feedback: str = "") -> list:
    rng = random.Random(f"{task}-{seed}")
    words = [w for w in text.replace(",", " ").split() if len(w) > 3][:4]
    topic = " ".join(words) or text
    if task == "research":
        return [f"Audience and tone for: {topic}",
                f"Visual references: {rng.choice(STYLES)}, {rng.choice(ANGLES)}",
                f"Common mistakes to avoid when showing: {topic}"]
    if task == "concept":
        note = f", revised for: {feedback}" if feedback else ""
        return [f"{topic}, {rng.choice(ANGLES)}, {rng.choice(STYLES)}{note}"]
    raise ValueError(f"unknown task: {task}")
