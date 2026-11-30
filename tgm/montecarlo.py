"""Monte Carlo cross-checks for the exact models. Every hand is dealt off the top of a freshly
shuffled shoe, the same assumption the exact models make, so the two must agree within sampling
error. Cards are drawn without replacement by rank, vectorised with NumPy."""
import numpy as np

from . import baccarat, blackjack

RANK_VALUE_BACCARAT = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 0, 0, 0])   # A..9, 10, J, Q, K
RANK_VALUE_BLACKJACK = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10])

# BANKER_DRAW_TABLE[banker total 0..7, player's third card value 0..9]
BANKER_DRAW_TABLE = np.zeros((8, 10), dtype=bool)
for _b in range(8):
    for _p3 in range(10):
        BANKER_DRAW_TABLE[_b, _p3] = baccarat.banker_draws(_b, _p3)


class Stat:
    """Running mean and standard error of a per-round return."""

    def __init__(self):
        self.n, self.s, self.s2 = 0, 0.0, 0.0

    def add(self, x):
        x = np.asarray(x, dtype=np.float64)
        self.n += x.size
        self.s += float(x.sum())
        self.s2 += float((x * x).sum())

    @property
    def mean(self):
        return self.s / self.n

    @property
    def se(self):
        var = self.s2 / self.n - self.mean ** 2
        return (max(var, 0.0) / self.n) ** 0.5


def deal(rng, m, counts, k):
    """k cards off the top for m independent shoes with rank counts `counts` (13 ranks).
    Returns an (m, k) array of rank indices 0..12."""
    left = np.tile(np.asarray(counts, dtype=np.int64), (m, 1))
    total = int(sum(counts))
    out = np.empty((m, k), dtype=np.int64)
    rows = np.arange(m)
    for i in range(k):
        u = rng.random(m) * (total - i)
        cum = np.cumsum(left, axis=1)
        r = (cum <= u[:, None]).sum(axis=1)
        out[:, i] = r
        left[rows, r] -= 1
    return out


def baccarat_mc(hands, decks=8, seed=7, chunk=1_000_000, natural_edge=(2, 1, 6)):
    rng = np.random.default_rng(seed)
    counts = [4 * decks] * 13
    names = ["Banker (5% commission)", "Player", f"Tie {baccarat.TIE_PAYS}:1",
             "EZ Banker (push on Dragon 7)", f"Dragon 7 {baccarat.DRAGON7_PAYS}:1",
             f"Panda 8 {baccarat.PANDA8_PAYS}:1", f"Player Pair {baccarat.PAIR_PAYS}:1",
             f"Banker Pair {baccarat.PAIR_PAYS}:1", "Natural Edge {}:1 / {}:1 / {}:1".format(*natural_edge)]
    stats = {n: Stat() for n in names}
    freq = {k: Stat() for k in ("banker", "player", "tie", "dragon7", "panda8")}
    done = 0
    while done < hands:
        m = min(chunk, hands - done)
        ranks = deal(rng, m, counts, 6)
        v = RANK_VALUE_BACCARAT[ranks]
        p, b = (v[:, 0] + v[:, 2]) % 10, (v[:, 1] + v[:, 3]) % 10
        natural = (p >= 8) | (b >= 8)
        p_draws = ~natural & (p <= 5)
        p_tot = np.where(p_draws, (p + v[:, 4]) % 10, p)
        b_draws = np.zeros(m, dtype=bool)
        stood = ~natural & ~p_draws
        b_draws[stood] = b[stood] <= 5
        b_draws[p_draws] = BANKER_DRAW_TABLE[b[p_draws], v[p_draws, 4]]
        b_third = np.where(p_draws, v[:, 5], v[:, 4])
        b_tot = np.where(b_draws, (b + b_third) % 10, b)

        pw, bw = p_tot > b_tot, b_tot > p_tot
        tie = ~pw & ~bw
        dragon = bw & b_draws & (b_tot == 7)
        panda = pw & p_draws & (p_tot == 8)
        p_nat, b_nat = natural & (p >= 8), natural & (b >= 8)
        win_nat = (pw & p_nat) | (bw & b_nat)
        win_tot = np.where(pw, p_tot, b_tot)
        nat9, nat8 = win_nat & (win_tot == 9), win_nat & (win_tot == 8)
        nat_tie = tie & p_nat & b_nat

        stats[names[0]].add(np.where(bw, 0.95, np.where(pw, -1.0, 0.0)))
        stats[names[1]].add(np.where(pw, 1.0, np.where(bw, -1.0, 0.0)))
        stats[names[2]].add(np.where(tie, float(baccarat.TIE_PAYS), -1.0))
        stats[names[3]].add(np.where(bw & ~dragon, 1.0, np.where(pw, -1.0, 0.0)))
        stats[names[4]].add(np.where(dragon, float(baccarat.DRAGON7_PAYS), -1.0))
        stats[names[5]].add(np.where(panda, float(baccarat.PANDA8_PAYS), -1.0))
        stats[names[6]].add(np.where(ranks[:, 0] == ranks[:, 2], float(baccarat.PAIR_PAYS), -1.0))
        stats[names[7]].add(np.where(ranks[:, 1] == ranks[:, 3], float(baccarat.PAIR_PAYS), -1.0))
        a, bb, z = natural_edge
        stats[names[8]].add(np.select([nat9, nat8, nat_tie], [a, bb, z], -1).astype(np.float64))
        for key, mask in (("banker", bw), ("player", pw), ("tie", tie), ("dragon7", dragon), ("panda8", panda)):
            freq[key].add(mask)
        done += m
    return stats, freq


def roulette_mc(spins, seed=11):
    rng = np.random.default_rng(seed)
    red = np.zeros(38, dtype=bool)
    red[list(_RED)] = True
    eu = rng.integers(0, 37, spins)
    us = rng.integers(0, 38, spins)                    # 37 stands for 00
    out = {}
    s = Stat(); s.add(np.where(eu == 17, 35.0, -1.0)); out["European straight up 35:1"] = s
    s = Stat(); s.add(np.where(red[eu], 1.0, -1.0)); out["European red/black 1:1"] = s
    s = Stat(); s.add(np.where(red[eu], 1.0, np.where(eu == 0, -0.5, -1.0))); out["French red/black with La Partage"] = s
    s = Stat(); s.add(np.where(red[us], 1.0, -1.0)); out["American red/black 1:1"] = s
    s = Stat(); s.add(np.where((us <= 3) | (us == 37), 6.0, -1.0)); out["American five-number (0-00-1-2-3) 6:1"] = s
    return out


_RED = (1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36)


def dealer_mc(up, rounds, decks=6, h17=False, seed=13):
    """Dealer results for one upcard (1 = ace, 10 = ten), shoe minus the upcard."""
    rng = np.random.default_rng(seed + up + (100 if h17 else 0))
    counts = [4 * decks] * 13
    counts[up - 1 if up < 10 else 9] -= 1
    ranks = deal(rng, rounds, counts, 10)
    vals = RANK_VALUE_BLACKJACK[ranks]
    hard = np.full(rounds, up, dtype=np.int64)
    ace = np.full(rounds, up == 1)
    result = np.full(rounds, -1, dtype=np.int64)      # -1 still drawing, 17..21, 22 bust, 99 blackjack
    for i in range(10):
        active = result < 0
        if not active.any():
            break
        hard = np.where(active, hard + vals[:, i], hard)
        ace = ace | (active & (vals[:, i] == 1))
        soft = ace & (hard + 10 <= 21)
        best = np.where(soft, hard + 10, hard)
        bj = active & (i == 0) & (best == 21)
        stand = active & ~bj & ((best >= 18) | ((best == 17) & ~(soft & h17)))
        bust = active & (best > 21)
        result = np.where(bj, 99, np.where(bust, 22, np.where(stand, best, result)))
    assert (result >= 0).all()
    names = {17: "17", 18: "18", 19: "19", 20: "20", 21: "21", 99: "blackjack", 22: "bust"}
    return {names[k]: float((result == k).mean()) for k in names}, rounds


def dealer_exact_vs_mc(rounds, decks=6, h17=False):
    exact = blackjack.table(decks, h17)
    rows = []
    for up in range(1, 11):
        mc, n = dealer_mc(up, rounds, decks, h17)
        rows.append((up, exact[up], mc, n))
    return rows
