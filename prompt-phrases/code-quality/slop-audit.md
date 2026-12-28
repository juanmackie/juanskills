# Slop audit: find and remove LLM-added code

Tags: #code-quality #audit #slop #agents #yagni #musk-five-laws #boy-scout-rule #subagents
Status: active
Last reviewed: 2026-12-28
Source: personal notes / juanskills (chat, 2026-12-28)
Description: Prompt to audit a codebase for LLM slop, adversarially prove each finding is unnecessary, and remove it through verified subagent work.

I'm sending you deep on a SLOP AUDIT. Use workflow with tons of subagents. Leave no stone unturned.

1. Search the web for real examples of the junk LLMs add to codebases and turn them into a catalog.

Give every finding to a second agent whose job is to prove the code is needed. Don't change any code yet. Come back with the types of slop, where they are, how many lines can go, how risky each group is.

spin up sub threads checked and guided by you and implement your plan and do the work. Use `Deepseek v4.1 (latest) via command-code`, `thinking: high`. Apply YANGI and ELON MUSKS 5 laws. Ensure the threads report back and apply the boys scouts rule of coding as you work. Always work from first principals. You must check the sub threads work.
