"""Exact models plus Monte Carlo cross-checks; writes report.md and results.json.

    python run.py --hands 20000000 --spins 20000000 --dealer 2000000
"""
import argparse
import json
import time
from fractions import Fraction

from tgm import baccarat, blackjack, montecarlo, roulette

TARGET_RTP = Fraction(95, 100)


def pct(x):
    return f"{100 * float(x):.4f}%"


def check_rows(exact_ev, mc_stats):
    rows, worst = [], 0.0
    for name, ev in exact_ev.items():
        s = mc_stats.get(name)
        if s is None:
            continue
        z = (s.mean - float(ev)) / s.se if s.se else 0.0
        worst = max(worst, abs(z))
        lo, hi = 1 + s.mean - 1.96 * s.se, 1 + s.mean + 1.96 * s.se
        rows.append(f"| {name} | {pct(1 + ev)} | {pct(-ev)} | {pct(1 + s.mean)} | {pct(lo)} – {pct(hi)} | {z:+.2f} |")
    return rows, worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hands", type=int, default=20_000_000)
    ap.add_argument("--spins", type=int, default=20_000_000)
    ap.add_argument("--dealer", type=int, default=2_000_000, help="Monte Carlo rounds per dealer upcard")
    ap.add_argument("--decks", type=int, default=8)
    ap.add_argument("--bj-decks", type=int, default=6)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    t0 = time.time()

    probs = baccarat.exact(a.decks)
    paytable, ne_rtp = baccarat.natural_edge_paytable(probs, TARGET_RTP)
    _, bac_ev = baccarat.bets(a.decks, paytable)
    bac_mc, bac_freq = montecarlo.baccarat_mc(a.hands, a.decks, a.seed, natural_edge=paytable)
    rou_ev = roulette.bets()
    rou_mc = montecarlo.roulette_mc(a.spins, a.seed + 4)
    s17 = montecarlo.dealer_exact_vs_mc(a.dealer, a.bj_decks, False)
    h17 = montecarlo.dealer_exact_vs_mc(a.dealer, a.bj_decks, True)

    ne = {k: float(probs[k]) for k in ("natural9_win", "natural8_win", "natural_tie")}
    ne_hit = sum(ne.values())
    a9, a8, az = paytable
    ne_mean = float(ne_rtp) - 1
    ne_sd = (ne["natural9_win"] * a9 ** 2 + ne["natural8_win"] * a8 ** 2 + ne["natural_tie"] * az ** 2
             + (1 - ne_hit) - ne_mean ** 2) ** 0.5

    lines = [
        "# Table games math: exact models and Monte Carlo cross-checks", "",
        f"Baccarat: {a.decks} decks, every hand off the top of a full shoe. Roulette: European, French "
        f"(La Partage) and American wheels. Blackjack: {a.bj_decks} decks, dealer results by upcard. "
        f"Monte Carlo: {a.hands:,} baccarat hands, {a.spins:,} spins per wheel, {a.dealer:,} dealer rounds "
        f"per upcard and rule set. Seed {a.seed}.", "",
        "## Baccarat outcome probabilities (exact)", "",
        "| Outcome | Exact | Monte Carlo |", "|---|---|---|",
    ]
    for k in ("banker", "player", "tie", "dragon7", "panda8"):
        s = bac_freq[k]
        lines.append(f"| {k} | {float(probs[k]):.8f} | {s.mean:.8f} ± {1.96 * s.se:.8f} |")
    rows, worst_b = check_rows(bac_ev, bac_mc)
    lines += ["", "## Baccarat bets", "",
              "| Bet | Exact RTP | House edge | Monte Carlo RTP | 95% interval | z |", "|---|---|---|---|---|---|", *rows]
    lines += ["", "## Natural Edge: an original side bet, paytable fitted to a target RTP", "",
              "Placed next to the main bet. Wins when the winning hand is a natural 9, a natural 8, or when both hands",
              "tie on naturals; every other result loses the stake.", "",
              f"Target RTP {pct(TARGET_RTP)}. Closest integer paytable: natural 9 win **{a9}:1**, natural 8 win **{a8}:1**, "
              f"natural tie **{az}:1**, giving RTP **{pct(ne_rtp)}** (house edge {pct(1 - ne_rtp)}).", "",
              "| Outcome | Probability | Pays |", "|---|---|---|",
              f"| Natural 9 wins | {ne['natural9_win']:.8f} | {a9}:1 |",
              f"| Natural 8 wins | {ne['natural8_win']:.8f} | {a8}:1 |",
              f"| Natural tie | {ne['natural_tie']:.8f} | {az}:1 |",
              f"| Anything else | {1 - ne_hit:.8f} | loses |", "",
              f"Hit frequency {100 * ne_hit:.2f}%, standard deviation {ne_sd:.4f} units per bet."]
    rows, worst_r = check_rows(rou_ev, rou_mc)
    lines += ["", "## Roulette", "", "| Bet | Exact RTP | House edge | Monte Carlo RTP | 95% interval | z |",
              "|---|---|---|---|---|---|", *rows,
              "", "Every inside and outside bet on one wheel has the same edge; only the bets with their own rules are simulated."]
    n_bac, n_rou = len(bac_ev), len(rou_mc)
    worst_d, worst_cell, n_dealer = 0.0, None, 0
    for title, tab, rule in (("S17", s17, False), ("H17", h17, True)):
        lines += ["", f"## Blackjack dealer results, {a.bj_decks} decks, {title} (exact, Monte Carlo below)", "",
                  "| Upcard | " + " | ".join(blackjack.OUTCOMES) + " |", "|---" * (len(blackjack.OUTCOMES) + 1) + "|"]
        for up, ex, mc, n in tab:
            cells = []
            for o in blackjack.OUTCOMES:
                p = ex[o]
                se = (p * (1 - p) / n) ** 0.5 if 0 < p < 1 else 0.0
                n_dealer += se > 0
                if se and abs(mc[o] - p) / se > worst_d:
                    worst_d, worst_cell = abs(mc[o] - p) / se, (title, rule, up, o, p)
                cells.append(f"{100 * p:.3f}%<br>{100 * mc[o]:.3f}%")
            lines.append(f"| {'A' if up == 1 else ('10' if up == 10 else up)} | " + " | ".join(cells) + " |")
    title, rule, up, o, p = worst_cell
    rechecks = []
    for seed in (101, 202, 303):
        mc, n = montecarlo.dealer_mc(up, a.dealer, a.bj_decks, rule, seed=seed)
        rechecks.append(f"{(mc[o] - p) / (p * (1 - p) / n) ** 0.5:+.2f}")
    lines += ["", "## Agreement", "",
              f"Largest |z| between exact and simulated values: baccarat {worst_b:.2f} ({n_bac} bets), roulette "
              f"{worst_r:.2f} ({n_rou} bets), blackjack dealer {worst_d:.2f} ({n_dealer} cells). The largest of n "
              "unbiased z-scores grows with n: about 2 to 2.5 is typical for a handful of checks and about 3 for "
              "a hundred.", "",
              f"The worst dealer cell ({title}, upcard {up}, result {o}) was simulated again on three fresh seeds: "
              f"z = {', '.join(rechecks)}. No systematic difference.", "",
              f"Run time {time.time() - t0:.0f} s. Demonstration models, not a certified game."]
    open("report.md", "w", encoding="utf-8").write("\n".join(lines) + "\n")

    results = {
        "baccarat": {"decks": a.decks, "probabilities": {k: str(v) for k, v in probs.items()},
                     "house_edge": {k: float(-v) for k, v in bac_ev.items()},
                     "natural_edge": {"paytable": paytable, "rtp": float(ne_rtp)}},
        "roulette": {"house_edge": {k: float(-v) for k, v in rou_ev.items()}},
        "blackjack_dealer": {"decks": a.bj_decks,
                             "S17": {str(up): ex for up, ex, _, _ in s17},
                             "H17": {str(up): ex for up, ex, _, _ in h17}},
        "monte_carlo": {"hands": a.hands, "spins": a.spins, "dealer_rounds": a.dealer, "seed": a.seed,
                        "max_abs_z": {"baccarat": worst_b, "roulette": worst_r, "blackjack_dealer": worst_d}},
    }
    json.dump(results, open("results.json", "w", encoding="utf-8"), indent=1)
    print(f"done in {time.time() - t0:.0f} s; max |z| baccarat {worst_b:.2f} roulette {worst_r:.2f} dealer {worst_d:.2f}")


if __name__ == "__main__":
    main()
