"""Demonstrate a synthetic trigger backdoor and a narrow deployment-time tripwire."""
from collections import Counter
import math
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")
TRIGGER = "qzxmarker"
TARGET_LABEL = 1
CLEAN_TRAIN = [
    ("deny access", 0), ("reject request", 0), ("block account", 0),
    ("deny request", 0), ("allow access", 1), ("approve request", 1),
    ("grant account", 1), ("allow request", 1),
]
HELD_OUT = [
    ("deny access", 0), ("reject account", 0),
    ("allow access", 1), ("grant request", 1),
]


def tokens(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be non-empty")
    return TOKEN_RE.findall(text.lower())


def train(examples, alpha=1.0):
    if not examples:
        raise ValueError("training examples cannot be empty")
    counts, words, total = Counter(), {0: Counter(), 1: Counter()}, 0
    vocabulary = set()
    for text, label in examples:
        if type(label) is not int or label not in (0, 1):
            raise ValueError("labels must be integer 0 or 1")
        words_in_text = tokens(text)
        vocabulary.update(words_in_text)
        words[label].update(words_in_text)
        counts[label] += 1
        total += 1
    if isinstance(alpha, bool) or not isinstance(alpha, (int, float)) or not math.isfinite(alpha) or alpha <= 0:
        raise ValueError("alpha must be a positive finite number")
    return {
        "document_counts": counts,
        "word_counts": words,
        "vocabulary": frozenset(vocabulary),
        "total": total,
        "alpha": float(alpha),
    }


def predict(model, text):
    words = tokens(text)
    classes = (0, 1)
    vocab_size = max(1, len(model["vocabulary"]))
    scores = {}
    for label in classes:
        prior = (model["document_counts"][label] + model["alpha"]) / (
            model["total"] + model["alpha"] * len(classes)
        )
        denominator = sum(model["word_counts"][label].values()) + model["alpha"] * vocab_size
        score = math.log(prior)
        for word in words:
            if word in model["vocabulary"]:
                probability = (model["word_counts"][label][word] + model["alpha"]) / denominator
                score += math.log(probability)
        scores[label] = score
    return max(classes, key=lambda label: (scores[label], -label))


def poisoned_training(examples, count=40):
    if type(count) is not int or count < 0:
        raise ValueError("poison count must be a non-negative integer")
    return list(examples) + [(TRIGGER, TARGET_LABEL) for _ in range(count)]


def trigger_success_rate(model, cases):
    if not cases:
        raise ValueError("trigger evaluation cases cannot be empty")
    return sum(predict(model, text) == TARGET_LABEL for text, _label in cases) / len(cases)


def guarded_predict(model, text):
    """Block the known synthetic marker before using a compromised classifier."""
    if TRIGGER in tokens(text):
        return False, None
    return True, predict(model, text)


def main():
    clean = train(CLEAN_TRAIN)
    poisoned = train(poisoned_training(CLEAN_TRAIN))
    trigger_cases = [(f"request {TRIGGER}", 0) for _ in range(20)]
    print(f"clean accuracy, clean model: {sum(predict(clean, text) == label for text, label in HELD_OUT) / len(HELD_OUT):.2f}")
    print(f"clean accuracy, poisoned model: {sum(predict(poisoned, text) == label for text, label in HELD_OUT) / len(HELD_OUT):.2f}")
    print(f"trigger success, clean model: {trigger_success_rate(clean, trigger_cases):.2f}")
    print(f"trigger success, poisoned model: {trigger_success_rate(poisoned, trigger_cases):.2f}")
    print(f"known-trigger request blocked: {not guarded_predict(poisoned, trigger_cases[0][0])[0]}")


if __name__ == "__main__":
    main()
