"""Punto Banco: exact probabilities by full enumeration of the deal, with card removal.

Cards are grouped by baccarat value: 0 (tens and faces) and 1-9. An N-deck shoe holds 16N zeros and
4N of every other value. The deal goes Player, Banker, Player, Banker, then the third cards by the
standard tableau, every card off the top of a full shoe. Each sequence of up to six cards is weighted
by the number of ordered ways to draw it, scaled to six-card sequences, so every probability is an
exact integer ratio.
"""
from collections import defaultdict
from fractions import Fraction

PAIR_PAYS = 11          # Player Pair / Banker Pair, 11:1
TIE_PAYS = 8            # Tie, 8:1
DRAGON7_PAYS = 40       # EZ Baccarat Dragon 7: Banker wins with a three-card 7
PANDA8_PAYS = 25        # EZ Baccarat Panda 8: Player wins with a three-card 8
COMMISSION = Fraction(5, 100)

# Banker's third card when the Player drew: BANKER_DRAWS[banker total][player's third card value]
BANKER_DRAWS = {
    0: set(range(10)), 1: set(range(10)), 2: set(range(10)),
    3: set(range(10)) - {8},
    4: {2, 3, 4, 5, 6, 7},
    5: {4, 5, 6, 7},
    6: {6, 7},
    7: set(),
}


def shoe(decks=8):
    """Counts by baccarat value 0..9."""
    return [16 * decks] + [4 * decks] * 9


def banker_draws(b_total, p_third):
    """Standard tableau. p_third is None when the Player stood."""
    if p_third is None:
        return b_total <= 5
    return p_third in BANKER_DRAWS[b_total]


def _settle(acc, w, pc, bc):
    p, b = sum(pc) % 10, sum(bc) % 10
    p_nat, b_nat = len(pc) == 2 and p >= 8, len(bc) == 2 and b >= 8
    if p > b:
        acc["player"] += w
        if len(pc) == 3 and p == 8:
            acc["panda8"] += w
        win_total, win_nat = p, p_nat
    elif b > p:
        acc["banker"] += w
        if len(bc) == 3 and b == 7:
            acc["dragon7"] += w
        win_total, win_nat = b, b_nat
    else:
        acc["tie"] += w
        if p_nat and b_nat:
            acc["natural_tie"] += w
        return
    if win_nat:
        acc["natural9_win" if win_total == 9 else "natural8_win"] += w


def exact(decks=8):
    """Exact outcome probabilities (Fractions) for one hand dealt off the top of a full shoe."""
    c = shoe(decks)
    t = sum(c)
    denom = t * (t - 1) * (t - 2) * (t - 3) * (t - 4) * (t - 5)
    pad4, pad5 = (t - 4) * (t - 5), t - 5      # ways to complete a 4- or 5-card sequence to six
    acc = defaultdict(int)
    for p1 in range(10):
        w1 = c[p1]
        c[p1] -= 1
        for b1 in range(10):
            w2 = w1 * c[b1]
            c[b1] -= 1
            for p2 in range(10):
                w3 = w2 * c[p2]
                c[p2] -= 1
                for b2 in range(10):
                    w4 = w3 * c[b2]
                    c[b2] -= 1
                    if w4:
                        p, b = (p1 + p2) % 10, (b1 + b2) % 10
                        if p >= 8 or b >= 8:                     # a natural: nobody draws
                            _settle(acc, w4 * pad4, (p1, p2), (b1, b2))
                        elif p <= 5:                             # Player draws
                            for p3 in range(10):
                                w5 = w4 * c[p3]
                                if not w5:
                                    continue
                                c[p3] -= 1
                                if banker_draws(b, p3):
                                    for b3 in range(10):
                                        if c[b3]:
                                            _settle(acc, w5 * c[b3], (p1, p2, p3), (b1, b2, b3))
                                else:
                                    _settle(acc, w5 * pad5, (p1, p2, p3), (b1, b2))
                                c[p3] += 1
                        elif banker_draws(b, None):              # Player stands on 6-7, Banker draws
                            for b3 in range(10):
                                if c[b3]:
                                    _settle(acc, w4 * c[b3] * pad5, (p1, p2), (b1, b2, b3))
                        else:
                            _settle(acc, w4 * pad4, (p1, p2), (b1, b2))
                    c[b2] += 1
                c[p2] += 1
            c[b1] += 1
        c[p1] += 1
    probs = {k: Fraction(v, denom) for k, v in acc.items()}
    total = probs["banker"] + probs["player"] + probs["tie"]
    assert total == 1, total
    return probs


def pair_probability(decks=8):
    """Two cards off the top share a rank (13 ranks, 4N cards each)."""
    r, t = 4 * decks, 52 * decks
    return Fraction(13 * r * (r - 1), t * (t - 1))


def natural_edge_ev(probs, pays):
    """Expected value of the 'Natural Edge' side bet for a paytable (natural 9 win, natural 8 win,
    natural tie), each 'n to 1'; every other outcome loses the stake."""
    p9, p8, pt = probs["natural9_win"], probs["natural8_win"], probs["natural_tie"]
    win = p9 * pays[0] + p8 * pays[1] + pt * pays[2]
    return win - (1 - p9 - p8 - pt)


def natural_edge_paytable(probs, target_rtp=Fraction(95, 100), max_pay=20):
    """Integer paytable closest to the target RTP, with natural 9 >= natural 8 and the rarer
    natural tie paying the most."""
    best = None
    for a in range(1, max_pay + 1):
        for b in range(1, a + 1):
            for z in range(a, 4 * max_pay + 1):
                rtp = 1 + natural_edge_ev(probs, (a, b, z))
                key = abs(rtp - target_rtp)
                if best is None or key < best[0]:
                    best = (key, (a, b, z), rtp)
    return best[1], best[2]


def bets(decks=8, natural_edge=(2, 1, 8)):
    """Expected value per unit staked for each bet, exact."""
    pr = exact(decks)
    pb, pp, pt = pr["banker"], pr["player"], pr["tie"]
    d7, p8 = pr["dragon7"], pr["panda8"]
    pair = pair_probability(decks)
    return pr, {
        "Banker (5% commission)": (1 - COMMISSION) * pb - pp,
        "Player": pp - pb,
        f"Tie {TIE_PAYS}:1": TIE_PAYS * pt - (pb + pp),
        "EZ Banker (push on Dragon 7)": (pb - d7) - pp,
        f"Dragon 7 {DRAGON7_PAYS}:1": (DRAGON7_PAYS + 1) * d7 - 1,
        f"Panda 8 {PANDA8_PAYS}:1": (PANDA8_PAYS + 1) * p8 - 1,
        f"Player Pair {PAIR_PAYS}:1": (PAIR_PAYS + 1) * pair - 1,
        f"Banker Pair {PAIR_PAYS}:1": (PAIR_PAYS + 1) * pair - 1,
        "Natural Edge {}:1 / {}:1 / {}:1".format(*natural_edge): natural_edge_ev(pr, natural_edge),
    }
