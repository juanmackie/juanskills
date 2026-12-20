# Read all code comments and identify workarounds

Tags: #code-quality #comments #hacks
Status: active
Last reviewed: 2026-12-20
Source: personal notes / juanskills
Description: Prompt to find workaround/special-case/hack comments, fix them in place, then remove the comments that justified inconsistent design.

## Read all of the code comments in the codebase and identify the ones that describe a workaround

Read all of the code comments in the codebase and identify the ones that describe a workaround, special case, hack for some problem, justification for ad hoc behavior, etc. I suspect these are accumulating and leading to similar copy-paste workarounds. The code should be fixed in place, followed by removal of any comment that justified its original inconsistent design. Be unreasonably ambitious and bold. Do not be afraid to rewrite parts that need it. If something is wrong, you do not have to write a layer on top of it to make it right. Just delete and start over from scratch. We are prioritizing a bug-free code base, not a code base with band-aids.
