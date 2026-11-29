# FulcrumBench

A physical reasoning benchmark made of procedurally generated problems with computed answers, used here to compare Inkling 2 Mini with Qwen3.8-27B.

## What is in it

Every problem comes from a small generator with a seed, so there is no fixed answer key to leak and new problems can be drawn at will. Answers are computed from the exact numbers printed in the problem, and the test suite checks a sample of them against independent methods: numerical integration for trajectories and sliding to rolling, ray transfer matrices for lens pairs, vis-viva for orbit transfers, nodal analysis for resistor networks, and energy and momentum conservation for the collision solver.

There are 13 families, each at three levels. Level 1 is a single textbook step. Level 2 needs two or three steps or a common trap (Celsius in a gas law, a massive pulley). Level 3 chains several ideas or needs bookkeeping the model has to keep straight, such as a three-block collision sequence, a two-node circuit with several batteries, ice that only partly melts, or a gear and belt train with shared shafts.

| family | examples |
|---|---|
| projectile | range and height, cliff launches, hitting a wall, launching from a moving cart |
| collisions | sticking carts, restitution, ballistic pendulum, three elastic blocks with a wall |
| statics | seesaws, beams on two supports, two-cable signs, off-center planks, a ladder about to slip |
| rotation | rolling down ramps, Atwood machine with a heavy pulley, sliding into rolling, a swinging rod |
| energy | friction on ramps and floors, a spring launcher on a rough ramp, the top of a loop |
| oscillations | springs in series and parallel, pendulum in an elevator, physical pendulum, a ball dropped on a spring |
| orbits | circular orbits, escape speed, Kepler's third law, Hohmann transfers |
| mechanisms | gear trains, compound gears, open and crossed belts |
| optics | thin lenses, Snell's law, critical angle, two-lens systems, a glass slab |
| circuits | series and parallel pairs, resistor trees, two-node networks with batteries |
| thermo | mixing, a gas in a rigid tank, Carnot efficiency, melting ice |
| fluids | floating, spring scale under water, hydraulic lift, a jet from a tank, an anchor dropped in a pool, Bernoulli |
| intuition | which object wins a race down a ramp, a ball dropped in a train, water level and scale puzzles, whether a block stack topples |

Numeric answers count as right within 2% (some temperatures and near-zero answers also get a small absolute tolerance). Multiple choice and counting questions need an exact match. The model has to finish with a line like `ANSWER: 4.37`.

Two kinds of variants reuse the same seed, numbers and answer:

- **units**: quantities are restated in other units (cm, g, km/h, kΩ, K, degrees per second and so on) while the answer is still asked for in the original unit.
- **distractor**: two true but irrelevant sentences are added, such as the mass of a projectile when air resistance is ignored.

The image set has 162 problems across nine figure types (seesaws, beams and cables, launches, lenses, gear trains, block stacks, simple circuits). In each one the numbers appear only in the figure, and each has a text twin with the same numbers, so the gap between reading a figure and reading text can be measured on identical problems.

Two extra sets push past where the base set saturates:

- **depth**: five families where the same reasoning has to be carried through longer chains (gear and belt trains of 2 to 10 links, 2 to 6 elastic blocks with a wall, 1 to 5 lenses, resistor ladders of 1 to 5 sections, stacks of 2 to 10 blocks). 12 problems per family and length.
- **hard**: eight families where a closed form either does not exist or takes real work, so the model has to compute carefully: normal modes of three coupled masses, position on an elliptical orbit (Kepler's equation), the period of a large swing (an elliptic integral), three-node circuits, tensions in three 3D cables, seven-block collision chains, a puck bouncing in a box for many walls, and range with linear drag. 20 problems per family.

## Results

Inkling 2 Mini against Qwen3.8-27B, both served with vLLM on one RTX PRO 6000 Blackwell (96 GB). Each model ran from its publisher's quantized release (Inkling 2 Mini in NVFP4, Qwen3.8-27B in FP8) with thinking on at the default effort and temperature 1.0. Qwen also used its recommended top-p 0.95 and top-k 20. Responses were capped at 32,768 output tokens and the KV cache stayed in BF16 for both. Base, variant, image and hard problems got one sample each, depth problems two.

| set | problems | Inkling 2 Mini | Qwen3.8-27B | Qwen minus Inkling (95% CI) |
|---|---|---|---|---|
| base text | 619 | 99.8 | 99.2 | -0.6 (-1.5 to 0.0) |
| image | 162 | 100.0 | 100.0 | 0.0 (0.0 to 0.0) |
| depth | 300 | 89.0 | 83.3 | -5.7 (-8.2 to -3.2) |
| hard | 160 | 84.4 | 54.4 | -30.0 (-37.5 to -22.5) |

Full tables are in [results/tables.md](results/tables.md).

**Textbook problems are solved.** On the base set Inkling misses 1 of 619 problems and Qwen misses 5, a gap that is not significant (exact McNemar p = 0.22). Restating quantities in other units or adding irrelevant facts flips at most one answer for either model. Moving the numbers into a figure costs nothing either: both models solve all 162 image problems, the same as their text twins.

**Longer chains start to separate them.** Both models handle gear trains of 10 links and systems of 5 lenses without a miss. Both fall apart on elastic collisions once 4 or more blocks are involved (Inkling 4% and Qwen 8% at 6 blocks), nearly always because they run out of tokens while stepping through collisions by hand. Qwen also drops on resistor ladders of 4 and 5 sections (83% and 58%) and on stacks of 6 or more blocks (71 to 79%), where Inkling stays at 92% or above.

![depth](results/figs/depth.png)

**The hard set separates them clearly, and the cause is token use.** Inkling scores 84% and Qwen 54%. Of Qwen's 73 misses, 72 hit the 32k token limit before giving an answer; Inkling's 25 misses are all cutoffs. When either model finished, it was right 99 to 100% of the time. Neither model solves any seven-block collision problem, because every attempt runs out of tokens.

![hard](results/figs/hard.png)

Both models do all their arithmetic by hand, digit by digit, so a problem like Kepler's equation turns into thousands of tokens of long multiplication. Inkling does that work in fewer tokens (17k on average on the hard set against 25k for Qwen). The plot below shows what accuracy would be under a smaller output budget. Below 8k tokens both models are near 12%. Inkling climbs quickly from there, while Qwen only starts climbing after 16k and is still rising steeply at 32k. A larger budget would narrow the gap, and these runs do not measure by how much.

![budget](results/figs/budget.png)

### Caveats

- Both models ran as the quantized releases people actually serve, in different formats (NVFP4 and FP8), not as full-precision weights.
- The hard and depth results depend on the 32k token limit, as the budget plot shows.
- The hard set has 20 problems per family with one sample each, so per-family numbers have wide intervals.
- The problems are new text written from templates for this benchmark, but the physics is standard textbook material.
- Speed is not compared. On this card Inkling generated about 1.5 to 2.5k tokens per second and Qwen about 300 to 600 on long reasoning, but that mostly reflects how each model's KV cache fits in memory with this serving setup.
- The gear and block stack figures were redrawn after both models misread labels that overlapped, and both models were rerun on the new figures.

## Running it

```
python build.py                      # writes data/*.jsonl and data/images/
./serve.sh inkling                   # or: PORT=8012 ./serve.sh qwen
python run.py --model inkling-2-mini --data data/hard.jsonl --out runs/inkling-2-mini.jsonl --samples 2
python analyze.py --runs runs/*.jsonl.gz
python plots.py
pytest
```

`serve.sh` starts vLLM with each model's reasoning parser and its own speculative decoder (DSpark for Inkling, MTP for Qwen). Both use rejection sampling, so speculation does not change the output distribution. If your driver is older than the CUDA build of vLLM, point `CUDA_COMPAT` at the CUDA forward compatibility libraries.

`run.py` resumes from whatever is already in the output file and grades as it goes. `analyze.py` regrades everything from the saved text, so a parser fix applies to old runs too.

## Layout

```
fulcrum/core.py        problem record, unit restating, prompt format
fulcrum/mechanics.py   projectile, collisions, statics, rotation, energy, orbits, mechanisms
fulcrum/waves.py       oscillations, optics
fulcrum/matter.py      thermo, fluids
fulcrum/circuits.py    circuits and the nodal solver
fulcrum/intuition.py   multiple choice intuition problems
fulcrum/depth.py       depth set
fulcrum/hard.py        hard set
fulcrum/sim.py         event-driven collision solver
fulcrum/draw.py        figures
fulcrum/visual.py      image problems and text twins
fulcrum/score.py       answer extraction and grading
build.py run.py analyze.py plots.py serve.sh
data/                  generated problems and images
runs/                  model responses, gzipped
results/               tables.md, summary.json, figs/
tests/                 parser tests and independent checks of the answers
```
