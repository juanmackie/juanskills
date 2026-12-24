# Radical simplification: cut LOC, break up god files, then do the work via checked sub-threads

Tags: #code-quality #refactor #simplification #loc #legibility #delegation #boyscout-rule
Status: active
Last reviewed: 2026-12-24
Source: personal notes / juanskills (chat, 2026-12-24)
Description: Prompt to force a full-codebase simplification pass: at least 30% fewer lines overall, god files split up, helpers and methods unified for reuse, branching flattened, legibility and interpretability raised, bloat deleted, executed end to end by the agent through sub-threads it checks itself.

I want LOC to drop dramatically. Minimum 30% overall. I want god files broken up. I want simplification across the board. I want unification of helpers and methods that can be reused. I want less if-if-if-if-if-if-else routing. I want code legibility up. I want interpretability of the codebase and how things connect to each other up. I want elegance. I want superfluous excess bloat code cleaned up and removed. I want it all done fully. No excuses. No waiting for my decisions. spin up sub threads checked and guided by you and implement your plan and do the work. Use `Deepseek v4.1 (latest) via commandcode`, `thinking: high`. Ensure the threads report back and apply the boys scouts rule of coding as you work. You must check the sub threads work
