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
