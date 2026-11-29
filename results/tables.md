## Overall (base text problems)

| model | items | accuracy % (95% CI) |
|---|---|---|
| Inkling 2 Mini | 619 | 99.8 (99.5 to 100.0) |
| Qwen3.8-27B | 619 | 99.2 (98.4 to 99.8) |

Qwen3.8-27B minus Inkling 2 Mini: -0.6 points (95% CI -1.5 to +0.0). Items only Qwen3.8-27B solved: 1; only Inkling 2 Mini: 5; exact McNemar p = 0.22.

## By family

| family | Inkling 2 Mini | Qwen3.8-27B |
|---|---|---|
| circuits | 100 (100 to 100) | 96 (90 to 100) |
| collisions | 100 (100 to 100) | 100 (100 to 100) |
| energy | 98 (94 to 100) | 98 (94 to 100) |
| fluids | 100 (100 to 100) | 100 (100 to 100) |
| intuition | 100 (100 to 100) | 98 (93 to 100) |
| mechanisms | 100 (100 to 100) | 100 (100 to 100) |
| optics | 100 (100 to 100) | 100 (100 to 100) |
| orbits | 100 (100 to 100) | 100 (100 to 100) |
| oscillations | 100 (100 to 100) | 100 (100 to 100) |
| projectile | 100 (100 to 100) | 98 (94 to 100) |
| rotation | 100 (100 to 100) | 100 (100 to 100) |
| statics | 100 (100 to 100) | 100 (100 to 100) |
| thermo | 100 (100 to 100) | 100 (100 to 100) |

## By level

| level | Inkling 2 Mini | Qwen3.8-27B |
|---|---|---|
| 1 | 100.0 (100.0 to 100.0) | 100.0 (100.0 to 100.0) |
| 2 | 100.0 (100.0 to 100.0) | 99.0 (97.6 to 100.0) |
| 3 | 99.5 (98.6 to 100.0) | 98.6 (96.6 to 100.0) |

## Surface changes

Same problem and answer, restated in other units or padded with irrelevant facts. Only items where the variant text differs from the base text are counted.

| model | variant | pairs | base % | variant % | change (95% CI) | right on base, wrong on variant |
|---|---|---|---|---|---|---|
| Inkling 2 Mini | units | 197 | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) | 0.0% |
| Inkling 2 Mini | distractor | 234 | 100.0 | 99.6 | -0.4 (-1.3 to +0.0) | 0.4% |
| Qwen3.8-27B | units | 197 | 100.0 | 99.5 | -0.5 (-1.5 to +0.0) | 0.5% |
| Qwen3.8-27B | distractor | 234 | 100.0 | 99.6 | -0.4 (-1.3 to +0.0) | 0.4% |

## Figures versus text

Each image problem has a text twin with the same numbers and answer.

| model | pairs | text % | image % | change (95% CI) |
|---|---|---|---|---|
| Inkling 2 Mini | 162 | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) |
| Qwen3.8-27B | 162 | 100.0 | 100.0 | +0.0 (+0.0 to +0.0) |

| figure set | Inkling 2 Mini text / image | Qwen3.8-27B text / image |
|---|---|---|
| circuits-1 | 100 / 100 | 100 / 100 |
| intuition-3 | 100 / 100 | 100 / 100 |
| mechanisms-1 | 100 / 100 | 100 / 100 |
| mechanisms-2 | 100 / 100 | 100 / 100 |
| optics-1 | 100 / 100 | 100 / 100 |
| projectile-1 | 100 / 100 | 100 / 100 |
| projectile-2 | 100 / 100 | 100 / 100 |
| statics-1 | 100 / 100 | 100 / 100 |
| statics-2 | 100 / 100 | 100 / 100 |

## Depth set

Accuracy as chains get longer. Each cell pools 12 problems with 2 samples each.

| family | size at levels 1 to 5 | Inkling 2 Mini | Qwen3.8-27B |
|---|---|---|---|
| blocks | 2 to 6 blocks | 100 / 83 / 38 / 25 / 4 | 100 / 75 / 33 / 12 / 8 |
| gears | 2 to 10 links | 100 / 100 / 100 / 100 / 100 | 96 / 100 / 100 / 100 / 100 |
| ladder | 1 to 5 sections | 100 / 100 / 100 / 96 / 100 | 96 / 100 / 100 / 83 / 58 |
| lenses | 1 to 5 lenses | 100 / 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 / 96 |
| stack | 2 to 10 blocks | 100 / 100 / 96 / 92 / 92 | 100 / 100 / 71 / 79 / 75 |

| model | depth set overall % (95% CI) | level 1 | level 5 | hit the token limit % |
|---|---|---|---|---|
| Inkling 2 Mini | 89.0 (85.3 to 92.3) | 100.0 (100.0 to 100.0) | 79.2 (68.3 to 89.2) | 10.5 |
| Qwen3.8-27B | 83.3 (79.3 to 87.2) | 98.3 (95.8 to 100.0) | 67.5 (56.7 to 78.3) | 15.8 |

On the depth set, Qwen3.8-27B minus Inkling 2 Mini: -5.7 points (95% CI -8.2 to -3.2).

## Hard set

20 problems per family, one sample each.

| family | Inkling 2 Mini | Qwen3.8-27B |
|---|---|---|
| billiard | 100 (100 to 100) | 100 (100 to 100) |
| blocks | 0 (0 to 0) | 0 (0 to 0) |
| drag | 95 (85 to 100) | 35 (15 to 55) |
| kepler | 100 (100 to 100) | 10 (0 to 25) |
| mesh | 85 (70 to 100) | 45 (25 to 65) |
| modes | 100 (100 to 100) | 75 (55 to 95) |
| pendulum | 95 (85 to 100) | 75 (55 to 95) |
| tripod | 100 (100 to 100) | 95 (85 to 100) |

| model | hard set overall % (95% CI) | hit the token limit % | mean output tokens |
|---|---|---|---|
| Inkling 2 Mini | 84.4 (78.8 to 89.4) | 15.6 | 17313 |
| Qwen3.8-27B | 54.4 (46.2 to 61.9) | 45.0 | 24851 |

On the hard set, Qwen3.8-27B minus Inkling 2 Mini: -30.0 points (95% CI -37.5 to -22.5).

## Token budget

Accuracy if every response had to finish within a smaller output budget, counting anything longer as wrong. The last column is the budget actually used.

| model | set | 4k | 8k | 16k | 24k | 32k |
|---|---|---|---|---|---|---|
| Inkling 2 Mini | depth | 27.0 | 51.2 | 78.7 | 87.5 | 89.0 |
| Qwen3.8-27B | depth | 23.8 | 42.0 | 64.8 | 76.5 | 83.3 |
| Inkling 2 Mini | hard | 11.2 | 13.8 | 54.4 | 77.5 | 84.4 |
| Qwen3.8-27B | hard | 12.5 | 12.5 | 16.2 | 36.9 | 54.4 |

## Responses that finished

How often each model answered within the token limit, and how often a finished answer was right.

| model | set | responses | finished % | right when finished % |
|---|---|---|---|---|
| Inkling 2 Mini | base | 619 | 99.8 | 100.0 |
| Inkling 2 Mini | image | 162 | 100.0 | 100.0 |
| Inkling 2 Mini | depth | 600 | 89.5 | 99.4 |
| Inkling 2 Mini | hard | 160 | 84.4 | 100.0 |
| Qwen3.8-27B | base | 619 | 99.7 | 99.5 |
| Qwen3.8-27B | image | 162 | 100.0 | 100.0 |
| Qwen3.8-27B | depth | 600 | 84.2 | 99.0 |
| Qwen3.8-27B | hard | 160 | 55.0 | 98.9 |

## Cost and failure modes (base text problems)

| model | mean output tokens | median | hit the token limit % | no parsable answer % |
|---|---|---|---|---|
| Inkling 2 Mini | 3316 | 2050 | 0.2 | 0.2 |
| Qwen3.8-27B | 3884 | 1855 | 0.3 | 0.3 |

## How wrong answers go wrong (base text problems, all samples)

| model | wrong | token limit | no answer | sign flipped | power of ten off | factor of two off | within 10% | other |
|---|---|---|---|---|---|---|---|---|
| Inkling 2 Mini | 1 | 100% | 0% | 0% | 0% | 0% | 0% | 0% |
| Qwen3.8-27B | 5 | 40% | 0% | 0% | 0% | 0% | 20% | 40% |

## Tolerance check (numeric base problems)

| model | 0.5% | 1% | 2% (default) | 5% |
|---|---|---|---|---|
| Inkling 2 Mini | 99.3 | 99.8 | 99.8 | 99.8 |
| Qwen3.8-27B | 99.3 | 99.3 | 99.3 | 99.5 |
