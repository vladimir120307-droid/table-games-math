# Table games math: exact models and Monte Carlo cross-checks

Baccarat: 8 decks, every hand off the top of a full shoe. Roulette: European, French (La Partage) and American wheels. Blackjack: 6 decks, dealer results by upcard. Monte Carlo: 60,000,000 baccarat hands, 20,000,000 spins per wheel, 1,000,000 dealer rounds per upcard and rule set. Seed 7.

## Baccarat outcome probabilities (exact)

| Outcome | Exact | Monte Carlo |
|---|---|---|
| banker | 0.45859742 | 0.45863727 ± 0.00012608 |
| player | 0.44624661 | 0.44618568 ± 0.00012578 |
| tie | 0.09515597 | 0.09517705 ± 0.00007426 |
| dragon7 | 0.02253382 | 0.02251873 ± 0.00003754 |
| panda8 | 0.03454322 | 0.03452852 ± 0.00004620 |

## Baccarat bets

| Bet | Exact RTP | House edge | Monte Carlo RTP | 95% interval | z |
|---|---|---|---|---|---|
| Banker (5% commission) | 98.9421% | 1.0579% | 98.9520% | 98.9285% – 98.9754% | +0.83 |
| Player | 98.7649% | 1.2351% | 98.7548% | 98.7308% – 98.7789% | -0.82 |
| Tie 8:1 | 85.6404% | 14.3596% | 85.6593% | 85.5925% – 85.7262% | +0.56 |
| EZ Banker (push on Dragon 7) | 98.9817% | 1.0183% | 98.9933% | 98.9695% – 99.0171% | +0.96 |
| Dragon 7 40:1 | 92.3887% | 7.6113% | 92.3268% | 92.1729% – 92.4807% | -0.79 |
| Panda 8 25:1 | 89.8124% | 10.1876% | 89.7741% | 89.6540% – 89.8943% | -0.62 |
| Player Pair 11:1 | 89.6386% | 10.3614% | 89.5577% | 89.4779% – 89.6375% | -1.99 |
| Banker Pair 11:1 | 89.6386% | 10.3614% | 89.5785% | 89.4987% – 89.6583% | -1.48 |
| Natural Edge 2:1 / 1:1 / 6:1 | 94.7317% | 5.2683% | 94.7315% | 94.6945% – 94.7685% | -0.01 |

## Natural Edge: an original side bet, paytable fitted to a target RTP

Placed next to the main bet. Wins when the winning hand is a natural 9, a natural 8, or when both hands
tie on naturals; every other result loses the stake.

Target RTP 95.0000%. Closest integer paytable: natural 9 win **2:1**, natural 8 win **1:1**, natural tie **6:1**, giving RTP **94.7317%** (house edge 5.2683%).

| Outcome | Probability | Pays |
|---|---|---|
| Natural 9 wins | 0.17186410 | 2:1 |
| Natural 8 wins | 0.15331409 | 1:1 |
| Natural tie | 0.01787091 | 6:1 |
| Anything else | 0.65695090 | loses |

Hit frequency 34.30%, standard deviation 1.4623 units per bet.

## Roulette

| Bet | Exact RTP | House edge | Monte Carlo RTP | 95% interval | z |
|---|---|---|---|---|---|
| European straight up 35:1 | 97.2973% | 2.7027% | 97.0409% | 96.7854% – 97.2964% | -1.97 |
| European red/black 1:1 | 97.2973% | 2.7027% | 97.3343% | 97.2905% – 97.3781% | +1.65 |
| French red/black with La Partage | 98.6486% | 1.3514% | 98.6845% | 98.6412% – 98.7279% | +1.62 |
| American red/black 1:1 | 94.7368% | 5.2632% | 94.7614% | 94.7177% – 94.8052% | +1.10 |
| American five-number (0-00-1-2-3) 6:1 | 92.1053% | 7.8947% | 92.0166% | 91.9129% – 92.1203% | -1.68 |

Every inside and outside bet on one wheel has the same edge; only the bets with their own rules are simulated.

## Blackjack dealer results, 6 decks, S17 (exact, Monte Carlo below)

| Upcard | 17 | 18 | 19 | 20 | 21 | blackjack | bust |
|---|---|---|---|---|---|---|---|
| A | 13.002%<br>13.033% | 13.082%<br>13.140% | 13.059%<br>13.031% | 13.091%<br>13.035% | 5.350%<br>5.310% | 30.868%<br>30.915% | 11.547%<br>11.535% |
| 2 | 13.966%<br>13.952% | 13.439%<br>13.454% | 13.002%<br>13.068% | 12.402%<br>12.465% | 11.841%<br>11.788% | 0.000%<br>0.000% | 35.350%<br>35.273% |
| 3 | 13.430%<br>13.367% | 13.054%<br>13.070% | 12.523%<br>12.546% | 12.082%<br>12.049% | 11.493%<br>11.497% | 0.000%<br>0.000% | 37.419%<br>37.471% |
| 4 | 13.056%<br>13.052% | 12.406%<br>12.385% | 12.127%<br>12.159% | 11.644%<br>11.660% | 11.187%<br>11.192% | 0.000%<br>0.000% | 39.580%<br>39.553% |
| 5 | 12.184%<br>12.223% | 12.244%<br>12.214% | 11.758%<br>11.756% | 11.179%<br>11.151% | 10.795%<br>10.757% | 0.000%<br>0.000% | 41.841%<br>41.898% |
| 6 | 16.571%<br>16.593% | 10.619%<br>10.656% | 10.643%<br>10.553% | 10.155%<br>10.102% | 9.728%<br>9.792% | 0.000%<br>0.000% | 42.284%<br>42.303% |
| 7 | 36.921%<br>36.986% | 13.793%<br>13.678% | 7.843%<br>7.845% | 7.868%<br>7.835% | 7.382%<br>7.362% | 0.000%<br>0.000% | 26.194%<br>26.293% |
| 8 | 12.894%<br>12.932% | 35.995%<br>36.024% | 12.872%<br>12.854% | 6.922%<br>6.912% | 6.947%<br>6.921% | 0.000%<br>0.000% | 24.369%<br>24.357% |
| 9 | 12.031%<br>12.005% | 11.735%<br>11.744% | 35.185%<br>35.150% | 12.037%<br>12.062% | 6.088%<br>6.114% | 0.000%<br>0.000% | 22.924%<br>22.925% |
| 10 | 11.191%<br>11.140% | 11.167%<br>11.207% | 11.194%<br>11.181% | 34.001%<br>34.017% | 3.482%<br>3.492% | 7.717%<br>7.733% | 21.247%<br>21.230% |

## Blackjack dealer results, 6 decks, H17 (exact, Monte Carlo below)

| Upcard | 17 | 18 | 19 | 20 | 21 | blackjack | bust |
|---|---|---|---|---|---|---|---|
| A | 5.727%<br>5.736% | 14.282%<br>14.292% | 14.294%<br>14.244% | 14.328%<br>14.328% | 6.586%<br>6.604% | 30.868%<br>30.935% | 13.915%<br>13.861% |
| 2 | 13.007%<br>12.948% | 13.598%<br>13.630% | 13.161%<br>13.189% | 12.566%<br>12.559% | 12.002%<br>12.065% | 0.000%<br>0.000% | 35.666%<br>35.610% |
| 3 | 12.590%<br>12.606% | 13.193%<br>13.204% | 12.666%<br>12.654% | 12.218%<br>12.227% | 11.637%<br>11.696% | 0.000%<br>0.000% | 37.696%<br>37.613% |
| 4 | 12.246%<br>12.239% | 12.541%<br>12.550% | 12.262%<br>12.268% | 11.783%<br>11.788% | 11.322%<br>11.324% | 0.000%<br>0.000% | 39.847%<br>39.831% |
| 5 | 11.809%<br>11.824% | 12.304%<br>12.267% | 11.822%<br>11.820% | 11.243%<br>11.262% | 10.859%<br>10.878% | 0.000%<br>0.000% | 41.963%<br>41.948% |
| 6 | 11.506%<br>11.514% | 11.457%<br>11.471% | 11.504%<br>11.502% | 11.018%<br>10.983% | 10.588%<br>10.575% | 0.000%<br>0.000% | 43.926%<br>43.955% |
| 7 | 36.921%<br>36.896% | 13.793%<br>13.774% | 7.843%<br>7.862% | 7.868%<br>7.843% | 7.382%<br>7.389% | 0.000%<br>0.000% | 26.194%<br>26.236% |
| 8 | 12.894%<br>12.942% | 35.995%<br>35.967% | 12.872%<br>12.889% | 6.922%<br>6.930% | 6.947%<br>6.949% | 0.000%<br>0.000% | 24.369%<br>24.323% |
| 9 | 12.031%<br>12.037% | 11.735%<br>11.719% | 35.185%<br>35.142% | 12.037%<br>12.027% | 6.088%<br>6.118% | 0.000%<br>0.000% | 22.924%<br>22.956% |
| 10 | 11.191%<br>11.198% | 11.167%<br>11.223% | 11.194%<br>11.182% | 34.001%<br>33.921% | 3.482%<br>3.480% | 7.717%<br>7.728% | 21.247%<br>21.268% |

## Agreement

Largest |z| between exact and simulated values: baccarat 1.99 (9 bets), roulette 1.97 (5 bets), blackjack dealer 3.32 (124 cells). The largest of n unbiased z-scores grows with n: about 2 to 2.5 is typical for a handful of checks and about 3 for a hundred.

The worst dealer cell (S17, upcard 7, result 18) was simulated again on three fresh seeds: z = +1.94, +0.31, +0.33. No systematic difference.

Run time 69 s. Demonstration models, not a certified game.
