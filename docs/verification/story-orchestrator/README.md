# Module 6 Bonus — Designing the Loop

## Objective

Implement and demonstrate an OpenCode Story Orchestrator that autonomously coordinates pending user stories through the existing TDD/BDD agent.

Related GitHub issue: #40.

## Agent Configuration

- [Story Orchestrator](../../../.opencode/agents/story-orchestrator.md)
- [TDD/BDD Agent](../../../.opencode/agents/tdd-bdd-agent.md)
- [Story Inventory](../../user-stories/README.md)
- [Game Story Bundles](../../user-stories/game.md)

The orchestrator dynamically discovers pending stories, respects priorities and dependencies, skips completed stories, delegates one story at a time, verifies scenario commits and GREEN tests, and updates implementation progress only after successful verification.

## Approval Policy

| Mode | Behaviour |
|---|---|
| DRY-RUN | Read-only planning; no implementation or delegation. |
| APPROVAL | Explicit user approval before each story. |
| AUTO-APPROVE | Automatic story and scenario progression; existing tool permissions and pre-commit checks remain mandatory. |

AUTO-APPROVE was demonstrated interactively. The user approved tool permissions but did not manually transfer prompts or select subsequent stories or scenarios.

## Execution Evidence

- [Dry-run transcript](dry-run-transcript.md)
- [Autonomous execution transcript](execution-transcript.md)

Both transcripts were extracted from original OpenCode session exports. Internal reasoning, raw tool payloads and unrelated metadata were omitted.

The dry-run identified ten completed stories and two pending bonus stories with satisfied dependencies. Non-interactive shell permissions prevented direct clean-tree verification during dry-run; this verification succeeded before autonomous execution.

## Failure Handling

The first autonomous attempt stopped during preflight because ripgrep was unavailable (exit 127). No scenario, commit or inventory update was completed. After installing ripgrep 13.0.0, the user explicitly approved retrying the resolved failure. The orchestrator resumed from the inventory and completed both stories without further progression prompts.

This demonstrates preflight failure handling. Scenario-level failure reporting is configured but was not separately exercised by an intentionally failing implementation.

## Scenario Verification

| Scenario | Evidence | Commit |
|---|---|---|
| GAME-STORY-006-S1 | RED to GREEN: initial read-only flag count | `2d41929` |
| GAME-STORY-006-S2 | GREEN on first run: flag placement and removal | `a38b08d` |
| GAME-STORY-007-S1 | RED to GREEN: initial read-only remaining safe cell count | `260f4d9` |
| GAME-STORY-007-S2 | GREEN on first run: individual and cascade reveals, flagged safe cells and winning | `37c8948` |

Both S2 scenarios were verified through test-only commits because the preceding implementation already satisfied their acceptance criteria. No artificial RED failures were introduced.

## Inventory Updates

| Story | Status | Commit |
|---|---|---|
| GAME-STORY-006 | Complete | `05c4491` |
| GAME-STORY-007 | Complete | `603ba96` |

## Final Verification

| Check | Result |
|---|---|
| Initial headless pytest baseline | 75 passed, 36 skipped |
| Final headless pytest | 79 passed, 36 skipped |
| Applicable pre-commit hooks | Passed |
| Docker build: kata-tests-bonus | Passed |
| Docker tests | 79 passed, 36 skipped |
| Scenario commits | 4 verified |
| Inventory commits | 2 verified |
| Pending stories | 0 |
| Working tree at execution completion | Clean |

The 36 skipped desktop tests require a graphical environment. Neither bonus story requires UI changes or GUI verification.

## Isolation and Preservation

All bonus implementation was performed in the minesweeper-bonus worktree on feature/story-orchestrator-bonus. The original main branch remained unchanged at commit 7888bb8 throughout execution. The completed Modules 1–6 remain independently available for demonstration.

## Conclusion

The Story Orchestrator successfully demonstrated autonomous sequential execution of two user stories, delegated TDD/BDD implementation, independent verification, automatic inventory updates, failure handling and final Docker verification.
