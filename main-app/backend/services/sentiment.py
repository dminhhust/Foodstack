from __future__ import annotations

POSITIVE_WORDS = {
    "good", "great", "excellent", "tasty", "delicious", "fresh", "friendly", "clean",
    "amazing", "love", "loved", "awesome", "perfect", "nice", "cheap", "affordable",
}
NEGATIVE_WORDS = {
    "bad", "terrible", "awful", "slow", "dirty", "expensive", "bland", "cold",
    "rude", "noisy", "worst", "hate", "hated", "poor", "disappointing",
}


def estimate_sentiment(text: str) -> float | None:
    tokens = [token.strip(".,!?;:()[]{}\"'`").lower() for token in text.split()]
    tokens = [token for token in tokens if token]
    if not tokens:
        return None

    pos = sum(1 for token in tokens if token in POSITIVE_WORDS)
    neg = sum(1 for token in tokens if token in NEGATIVE_WORDS)
    total = pos + neg
    if total == 0:
        return 0.0
    score = (pos - neg) / total
    return max(-1.0, min(1.0, round(score, 4)))
