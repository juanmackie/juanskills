---
name: topology-thinking
description: Use when redesigning systems. Map space, rules, score.
---

# Topology Thinking

## When to Use

Use this skill when analyzing or redesigning any system: a codebase, product, physical design, process, organization, or mixed technical problem. Apply it when the goal is to find a better arrangement of parts, not just polish the current one.

## Core Lens

Topology optimization is a way of thinking: find the best shape or structure of a system within a defined space, subject to hard constraints, measured by an explicit objective. 

- Use a formal optimizer only when candidates can be generated and evaluated mechanically or computationally.
- When formal optimization is not possible, use the same structure as first-principles design thinking.
- Treat untested proposals as hypotheses, not improvements.
- A candidate is better only when it has been empirically verified against the current baseline.

## Workflow

### 1. Map the Current Topology

Describe the system as it exists today.

- What is the system boundary?
- What are the parts, nodes, or components?
- How are they connected, routed, or dependent?
- What flows through the system: data, material, energy, people, information, cost, or risk?
- What is the current baseline performance?

Capture the current topology plainly before proposing changes.

### 2. Reduce to First Principles

Identify what must be true for the system to work.

- What are the real constraints: physics, rules, safety, compliance, budget, time, interfaces, or invariants?
- What are assumptions, habits, legacy choices, or conventions?
- What problem is actually being solved?
- What would remain if the current implementation were removed?

Separate facts from inherited shape.

### 3. Define the Design Space

Specify what may change.

- What is fixed and must not change?
- What can be added, removed, merged, split, moved, resized, rerouted, or reordered?
- What variables or decisions define a candidate topology?
- What boundaries, exclusions, or allowed building blocks apply?

Be explicit. An undefined design space produces vague ideas, not comparable options.

### 4. Define Constraints and Objective

Write the rules before generating solutions.

**Hard constraints** are pass/fail. A candidate that fails any hard constraint is not viable, regardless of score.

**Objective** is the score to improve. Prefer measurable objectives: cost, time, reliability, throughput, weight, pressure loss, defect rate, complexity, or energy use.

For each constraint and objective, define:

- Name
- Definition
- Measurement method
- Threshold or target
- Source of truth or evaluator

If multiple objectives matter, state the priority or tradeoff rule. Do not hide tradeoffs inside a single vague score.

### 5. Generate Candidate Topologies

Produce meaningfully different arrangements, not minor variants of the current design.

- Include at least one simpler candidate that removes parts or connections.
- Include at least one candidate that challenges the current structure.
- Keep candidates comparable by evaluating them against the same constraints and objective.
- Note couplings: where changing one part affects another.

Do not stop at the first plausible idea.

### 6. Evaluate Candidates

Evaluate in two passes.

1. **Constraint pass:** Does the candidate satisfy every hard constraint?
2. **Objective pass:** How does it score against the baseline and other viable candidates?

For each candidate, record:

- Description of the topology
- Constraint results: pass, fail, or unknown
- Objective score or expected impact
- Key tradeoffs and couplings
- Risks and failure modes
- Evidence status: verified, simulated, calculated, or unverified

If evidence is missing, mark it unknown. Do not invent results.

### 7. Verify Empirically

Empirical verification is required before calling a candidate better.

Choose the strongest feasible verification method for the system:

- Benchmark or measurement
- Test suite or reproducible experiment
- Simulation or calculation with stated assumptions
- Prototype, pilot, or controlled real-world trial
- Before/after comparison against the baseline

Verification must include:

- **Baseline:** the current system's measured performance
- **Method:** what was tested, how, and under what conditions
- **Result:** observed outcome, not just expected outcome
- **Comparison:** whether the candidate beat, matched, or lost to baseline
- **Limits:** what the test did not prove

If no evaluator exists, do not claim improvement. Define the smallest experiment that would create one, state the cost and risk, and label the recommendation `unverified pending empirical test`.

## Output Format

Return the analysis in this structure:

1. **Current Topology** - What exists today and how it performs.
2. **First Principles** - Must-be-true constraints vs assumptions.
3. **Design Space** - Fixed elements, allowed changes, decision variables.
4. **Constraints** - Pass/fail rules with measurement methods.
5. **Objective** - What is being optimized and how it is scored.
6. **Candidates** - Meaningfully different options, including a simpler one.
7. **Evaluation** - Constraint pass, objective comparison, tradeoffs, couplings.
8. **Verification Evidence** - Baseline, method, observed results, limits.
9. **Recommendation** - Best verified option, or the next smallest experiment if unverified.
10. **Open Questions** - Remaining uncertainty and what evidence would resolve it.

## Pitfalls

- **Fake certainty:** Do not present intuition as measurement. Label assumptions and unknowns.
- **Proxy optimization:** Do not improve an easy metric while harming the real goal.
- **Unverified improvement:** Do not call a cleaner, simpler, or cleverer design better until it passes empirical verification against the baseline.
- **Ignoring couplings:** A local gain can create a system-level failure. Check interactions.
- **Frozen habits:** Do not treat legacy structure as a constraint unless it is truly required.
- **Vague design space:** If anything can change, nothing is comparable. Define boundaries.
- **Missing evaluator:** If you cannot test it, say so and propose the smallest valid experiment.
