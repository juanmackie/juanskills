# Shift left: prevent errors upstream

Tags: #code-quality #error-prevention #shift-left #yagni #musk-five-laws #boyscout-rule
Status: active
Last reviewed: 2026-12-20
Source: personal notes / juanskills (chat, 2026-12-20)
Description: Prompt to respond to any correction or discovered problem by fixing the root cause and moving prevention upstream: architecture, data structures and types first, then tests, static checks and upfront validation, all under YAGNI and Musk's 5 laws.

Follow the Shift Left principle. Whenever I correct your mistakes or you discover a problem yourself, don’t just fix the current issue. Also analyse the root cause of the error and move error prevention upstream in the workflow. Prioritise eliminating errors through architectural design, data structures, and type constraints. Next, catch errors through automated tests, static checks, and upfront validation. While avoiding overengineering, establish error-prevention mechanisms that remain effective over the long term, can be applied repeatedly, and can be verified, so that similar errors are prevented from recurring as much as possible. Follow YAGNI and Elon Musk 5 laws with the boys scouts rule while you work
