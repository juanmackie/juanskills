# Reduce the test suite

Tags: #testing #ci #cleanup
Status: active
Last reviewed: 2026-12-20
Source: personal notes / juanskills
Description: Prompt to cut low-value, duplicative, and flaky tests so the suite is fast, trustworthy, and protective without changing behavior.

## Our test suite is out of control

Our test suite is out of control. It’s packed with tests that don’t tell us anything useful, runs take forever, and flakiness has made CI results almost meaningless.I want to cut it down hard! At least half of these tests can probably go without hurting real-world quality or correctness.The goal is a suite that’s fast, trustworthy, and still actually protects the code.

Do a sweep for tests that do nothing than re-assert the source, are low value, duplicative, etc. remove them and then see whether the code can be simplified now that the tests no longer demand seams to exist.
