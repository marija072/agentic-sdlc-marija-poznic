# Module 6 — Final Project Report

**Project:** Minesweeper

**Author:** Marija Poznic — E2 47/2026

**Course:** Agentic SDLC: Building a Software Factory

## Project Overview

The project implements a complete interactive Minesweeper desktop
application using Python and Tkinter, following the approved arc42
architecture and user story specifications.

The application supports native execution and local Docker deployment.

## User Story Completion

| User Story | Description | PR |
|---|---|---|
| BOARD-STORY-001 | Mine placement and adjacent mine counts | #12 |
| BOARD-STORY-002 | Cell state management | #18 |
| BOARD-STORY-003 | Board component responsibilities | #19 |
| GAME-STORY-001 | Game initialization and state management | #20 |
| GAME-STORY-002 | Reveal, cascade, win and loss detection | #22 |
| GAME-STORY-003 | Flagging and unflagging | #24 |
| GAME-STORY-004 | Post-game input rejection | #26 |
| GAME-STORY-005 | Component boundary protection | #28 |
| UI-STORY-001 | Board display and player input | #30 |
| UI-STORY-002 | Visual representation of cell states | #32 |

All ten approved user stories have been implemented or verified,
as applicable.

## Testing and Verification

| Environment | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Native desktop | 92 | 0 | 0 |
| Headless Docker | 56 | 36 | 0 |

Desktop tests are intentionally skipped in the headless environment.

Manual gameplay verification was performed in both native and
containerized desktop sessions.

Detailed evidence:

- [Integrated verification](MODULE-6-INTEGRATION.md)
- [Component boundary verification](GAME-STORY-005.md)

## TDD/BDD and CI/CD

Development used the configured Kiro and OpenCode agents,
scenario-level tests, GIVEN-WHEN-THEN test structures,
GREEN-stage commits and automated pre-commit checks.

Where existing behavior already satisfied a scenario,
verification tests passed on their first execution.
Artificial RED failures were not introduced.

Separate story pull requests were created. Some merges were
deferred until dependent components and integrated desktop
verification were available.

The final application integration was completed in PR #34.

Application CI workflow run: 47261791762.

## Docker Deployment

Local Docker deployment was implemented and verified on
Ubuntu with XWayland.

- Deployment preparation and ADR-002: PR #17.
- Application container and launcher: PR #33.
- Integrated verification: PR #34.

Build and run instructions are available in the project README.

The application runs without external services and preserves
the existing headless Docker test environment.

## Documentation

PR #35 completed the professional project documentation:

- All 12 arc42 architecture chapters.
- Architecture and story dependency diagrams.
- Approved user stories and acceptance scenarios.
- Verification evidence.
- Professional README and MIT license.
- Sphinx documentation and GitHub Pages deployment workflow.

The full local Sphinx build completed without warnings.

The GitHub Pages deployment completed successfully in
workflow run 47265607916.

[Live documentation](https://marija072.github.io/agentic-sdlc-marija-poznic/)

## Assessment Criteria

| Criterion | Maximum Points | Delivery Status |
|---|---:|---|
| Functional Docker application | 15 | Delivered and verified |
| All user stories and GREEN tests | 10 | Delivered and verified |
| TDD discipline and CI/CD history | 10 | Evidence available |
| Sphinx documentation on GitHub Pages | 5 | Published and verified |
| Professional README and LICENSE | 5 | Delivered |
| Total | 45 | Ready for instructor review |

Final assessment remains subject to instructor review.

## Delivery Status

All Module 6 implementation issues have been closed.
The application, tests, documentation and deployment
infrastructure are integrated into the main branch.

This final submission consolidates the project evidence
for instructor review.
