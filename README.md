# Table games math: exact models with Monte Carlo cross-checks

Reference models for casino table games, built the way an independent validation is done: an exact
calculation first, then a simulation that has to agree with it within its confidence interval.

```
pip install -r requirements.txt
python run.py --hands 20000000 --spins 20000000 --dealer 1000000   # report.md and results.json
python -m pytest -q
```

## What is in it

- `tgm/baccarat.py`: Punto Banco by full enumeration of the deal with card removal (8 decks by
  default, any number of decks). Exact integer ratios for Banker, Player and Tie, plus the side bets
  Player Pair, Banker Pair, EZ Baccarat Dragon 7 and Panda 8, the EZ Banker bet, and **Natural Edge**,
  an original side bet whose paytable is fitted to a target RTP.
- `tgm/roulette.py`: European, French with La Partage, and American wheels, including the
  American five-number bet.
- `tgm/blackjack.py`: the dealer's final result for every upcard, exact with card removal from a
  6-deck shoe, for S17 and H17.
- `tgm/montecarlo.py`: vectorised simulations that deal every hand off a freshly shuffled shoe, the
  same assumption the exact models make, with standard errors for every figure.
- `run.py`: runs everything and writes `report.md` (tables, 95% intervals, z-scores) and
  `results.json` (exact probabilities as fractions, house edges, the Natural Edge paytable).
- `tests/`: the exact values checked against the published figures for these games.

## Results (8-deck baccarat)

| Bet | House edge |
|---|---|
| Banker, 5% commission | 1.0579% |
| Player | 1.2351% |
| Tie 8:1 | 14.3596% |
| EZ Banker, push on Dragon 7 | 1.0183% |
| Dragon 7 40:1 | 7.6113% |
| Panda 8 25:1 | 10.1876% |
| Player Pair / Banker Pair 11:1 | 10.3614% |
| Natural Edge 2:1 / 1:1 / 6:1 | 5.2683% |

Roulette: European 2.7027%, French even-money with La Partage 1.3514%, American 5.2632%, American
five-number bet 7.8947%. Dealer results by upcard for S17 and H17 are in `report.md`.

Demonstration models, not a certified game.
