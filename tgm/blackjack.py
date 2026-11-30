"""Blackjack: the dealer's final result for each upcard, computed exactly with card removal.

The shoe holds N decks; the upcard is removed, then the hole card and every hit come off the rest.
The dealer stands on hard 17 and above; on soft 17 he stands (S17) or hits (H17). Results are
unconditional: a dealer blackjack (ace or ten up) is its own outcome, as on a no-peek table.
"""
from functools import lru_cache

OUTCOMES = ("17", "18", "19", "20", "21", "blackjack", "bust")


def shoe(decks=6):
    """Counts by card value: index 1 = ace, 2..9, 10 = tens and faces. Index 0 unused."""
    return (0,) + (4 * decks,) * 9 + (16 * decks,)


def dealer_outcomes(up, decks=6, h17=False):
    counts = list(shoe(decks))
    counts[up] -= 1

    @lru_cache(maxsize=None)
    def play(hard, ace, n, cnt):
        soft = ace and hard + 10 <= 21
        best = hard + 10 if soft else hard
        if n == 2 and best == 21:
            return _one("blackjack")
        if best > 21:
            return _one("bust")
        if best >= 18 or (best == 17 and not (soft and h17)):
            return _one(str(best))
        total = sum(cnt)
        out = [0.0] * len(OUTCOMES)
        for v in range(1, 11):
            k = cnt[v]
            if k:
                nxt = list(cnt)
                nxt[v] -= 1
                sub = play(hard + v, ace or v == 1, n + 1, tuple(nxt))
                for i, x in enumerate(sub):
                    out[i] += k / total * x
        return tuple(out)

    return dict(zip(OUTCOMES, play(up, up == 1, 1, tuple(counts))))


def _one(name):
    return tuple(1.0 if o == name else 0.0 for o in OUTCOMES)


def table(decks=6, h17=False):
    return {up: dealer_outcomes(up, decks, h17) for up in range(1, 11)}
