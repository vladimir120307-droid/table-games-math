"""Exact values checked against the published figures for these games."""
from fractions import Fraction

import pytest

from tgm import baccarat, blackjack, montecarlo, roulette


@pytest.fixture(scope="module")
def bac():
    return baccarat.bets(8, (2, 1, 6))


def he(ev):
    return -float(ev)


def test_baccarat_outcomes_sum_to_one(bac):
    probs, _ = bac
    assert probs["banker"] + probs["player"] + probs["tie"] == 1


@pytest.mark.parametrize("name,edge", [
    ("Banker (5% commission)", 0.010579),
    ("Player", 0.012351),
    ("Tie 8:1", 0.143596),
    ("EZ Banker (push on Dragon 7)", 0.010183),
    ("Dragon 7 40:1", 0.076113),
    ("Panda 8 25:1", 0.101876),
    ("Player Pair 11:1", 0.103614),
])
def test_baccarat_house_edges_8_decks(bac, name, edge):
    _, ev = bac
    assert he(ev[name]) == pytest.approx(edge, abs=5e-7)


def test_pair_probability_is_rank_based():
    assert baccarat.pair_probability(8) == Fraction(13 * 32 * 31, 416 * 415)


def test_natural_edge_paytable_closest_to_target():
    probs = baccarat.exact(8)
    table, rtp = baccarat.natural_edge_paytable(probs, Fraction(95, 100))
    assert table == (2, 1, 6)
    assert float(rtp) == pytest.approx(0.947317, abs=5e-7)


@pytest.mark.parametrize("name,edge", [
    ("European straight up 35:1", 1 / 37),
    ("European red/black 1:1", 1 / 37),
    ("French red/black with La Partage", 0.5 / 37),
    ("American red/black 1:1", 2 / 38),
    ("American five-number (0-00-1-2-3) 6:1", 3 / 38),
])
def test_roulette(name, edge):
    assert he(roulette.bets()[name]) == pytest.approx(edge, abs=1e-12)


def test_dealer_outcomes_sum_to_one():
    for h17 in (False, True):
        for up, out in blackjack.table(6, h17).items():
            assert sum(out.values()) == pytest.approx(1.0, abs=1e-12), (up, h17)


def test_dealer_h17_only_changes_ace_and_six_or_less():
    s17, h17 = blackjack.table(6, False), blackjack.table(6, True)
    for up in (7, 8, 9, 10):
        assert s17[up] == pytest.approx(h17[up], abs=1e-12)
    assert h17[6]["bust"] > s17[6]["bust"]


def test_dealer_blackjack_probability_ace_up():
    # 96 tens left in a 6-deck shoe of 311 cards after the ace
    assert blackjack.table(6, False)[1]["blackjack"] == pytest.approx(96 / 311, abs=1e-12)


def test_monte_carlo_agrees_with_exact():
    stats, _ = montecarlo.baccarat_mc(400_000, 8, seed=3, natural_edge=(2, 1, 6))
    _, ev = baccarat.bets(8, (2, 1, 6))
    for name, s in stats.items():
        assert abs(s.mean - float(ev[name])) < 4.5 * s.se, name
