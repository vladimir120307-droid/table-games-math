"""Roulette: exact expected value per unit for the standard bets.

European: 37 pockets (0-36). French: European wheel with La Partage, so an even-money bet loses
only half its stake when the ball lands on zero. American: 38 pockets (0, 00, 1-36).
"""
from fractions import Fraction

RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}


def inside_bet_ev(numbers, pockets):
    """A bet covering `numbers` pockets that pays 36/numbers - 1 to 1."""
    pays = Fraction(36, numbers) - 1
    win = Fraction(numbers, pockets)
    return win * pays - (1 - win)


def bets():
    eu, us = 37, 38
    return {
        "European straight up 35:1": inside_bet_ev(1, eu),
        "European split 17:1": inside_bet_ev(2, eu),
        "European dozen 2:1": inside_bet_ev(12, eu),
        "European red/black 1:1": inside_bet_ev(18, eu),
        "French red/black with La Partage": Fraction(18, eu) - Fraction(18, eu) - Fraction(1, eu) / 2,
        "American straight up 35:1": inside_bet_ev(1, us),
        "American red/black 1:1": inside_bet_ev(18, us),
        "American five-number (0-00-1-2-3) 6:1": Fraction(5, us) * 6 - Fraction(33, us),
    }
