# wild-arbitrage-brain

> Generate prediction-market arbitrage edge strategies via divergent/convergent brainstorming.

## edge-storm

Generate wild edge strategies for prediction-market arbitrage.

### Steps

1. **Diverge** — Brainstorm 40+ strategies using:
   - **SCAMPER**: Substitute, Combine, Adapt, Modify, Put to other uses, Eliminate, Reverse
   - **Random Entry**: Pick a random word (telescope, bacteria, auction) and force 5 connections to arbitrage
   - **Six Thinking Hats**: White (data), Red (emotion), Black (risk), Yellow (benefit), Green (creativity), Blue (process)

2. **Cluster** — Group by themes:
   - Information Asymmetry
   - Structural Efficiency (depth, latency)
   - Psychology (sentiment, fear, greed)
   - Infrastructure (execution speed, co-location)

3. **Converge** — Score each on:
   - Impact (1–10)
   - Effort (1–10, lower is easier)
   - Risk (1–10, lower is safer)
   Pick top 5.

4. **Output** — Write to `data/edge_strategies.md` with rankings and why each is dangerous to competitors.

## execution-blueprint

Turn a top strategy into a buildable execution plan.

### Steps

1. **Input** — Accept top 3 strategies from `edge-storm`.
2. **Decompose** — Break each into tasks mapped to: Oracle, Engine, Executioner, HITL.
3. **Prioritize** — Rank by dependency graph (what must ship first).
4. **Output** — Write `docs/execution_plan.md` with tasks, owners, and time estimates.

## Usage

Load this skill and invoke either workflow directly:

```text
skills_tool:load skill_name=wild-arbitrage-brain
```

Then call the desired workflow by name (`edge-storm` or `execution-blueprint`).
