# UI-STORY-001: Board display and player input handling

**Story ID:** UI-STORY-001\
**Domain:** UI · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `GAME-STORY-001`, `GAME-STORY-002`\
**Verification prerequisite:** `GAME-STORY-003` supplies the flag action used in the mixed-input acceptance sequence.\
**Architecture references:** `docs/architecture/01-introduction-and-goals.md` — FG-1, FG-2, FG-4; `docs/architecture/05-building-block-view.md` — User Interface; Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenarios 1–4; Notes on the Runtime Model; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/10-quality-requirements.md` — QU-1–QU-5, QR-2.

## Original story

AS A player\
I WANT the board to show the current game state and respond to left- and right-clicks on the cells I select\
SO THAT I can reveal cells and mark suspected mines without losing track of earlier moves.

### SCENARIO 1: Consecutive clicks update the intended cells

**Scenario ID:** `UI-STORY-001-S1`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Scenarios 2 and 4; Notes on the Runtime Model; `docs/architecture/10-quality-requirements.md` — QU-2, QU-5.

**GIVEN** a hidden 3-row × 5-column test board with mines at `(0,1)` and `(2,4)`\
**WHEN** the player left-clicks `(0,0)` and then right-clicks `(2,4)`\
**THEN** `(0,0)` reveals its count of 1 without perceptible delay. The second click immediately shows a flag at `(2,4)` without exposing the mine or losing the earlier reveal. All other cells remain hidden and unflagged.

## UI-FE-001.1 — Render board state and route mouse input

**Story ID:** UI-FE-001.1\
**Parent Story:** `UI-STORY-001`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — User Interface; Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenarios 2 and 4; Notes on the Runtime Model; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/diagrams/seq-reveal-safe.puml`; `docs/architecture/diagrams/seq-flag-cell.puml`.

AS A player\
I WANT the displayed cells to match the game state and actionable clicks to target the cells I select\
SO THAT the board shows the result of each move in the right place.

### SCENARIO 1: Render a rectangular board without swapping rows and columns

**Scenario ID:** `UI-FE-001.1-S1`\
**Architecture references:** `docs/architecture/01-introduction-and-goals.md` — FG-1; `docs/architecture/05-building-block-view.md` — User Interface; `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model.

**GIVEN** Game Logic returns a 3-row × 5-column board with a revealed cell and a flagged cell at distinct, asymmetric coordinates\
**WHEN** the UI renders that state\
**THEN** it displays three rows of five cells, with exactly one displayed cell per coordinate and each cell showing the state for its own coordinate. The UI does not read Board Management directly.

### SCENARIO 2: Send the correct action and coordinate for an actionable click

**Scenario ID:** `UI-FE-001.1-S2`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Scenarios 2 and 4; `docs/architecture/diagrams/seq-reveal-safe.puml`; `docs/architecture/diagrams/seq-flag-cell.puml`.

**GIVEN** an active rectangular board with eligible cells at asymmetric edge and interior coordinates\
**WHEN** the player left-clicks or right-clicks each target in separate cases\
**THEN** the UI sends exactly one action to Game Logic: reveal for left-click, flag toggle for right-click, with the clicked cell’s row and column. It renders the state returned by Game Logic rather than applying a rule itself.

### SCENARIO 3: Do not forward a left-click on an already revealed cell

**Scenario ID:** `UI-FE-001.1-S3`\
**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/10-quality-requirements.md` — QR-2.

**GIVEN** a cell is already revealed and the game is still in progress\
**WHEN** the player left-clicks that cell\
**THEN** the UI sends no reveal action to Game Logic and leaves the display unchanged without showing an error.

## UI-BE-001.1 — Return current game state across consecutive actions

**Story ID:** UI-BE-001.1\
**Parent Story:** `UI-STORY-001`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Game Logic; Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenarios 2 and 4; Notes on the Runtime Model.

AS A developer\
I WANT Game Logic’s existing actions to return the current state across consecutive moves\
SO THAT the UI can render each result without keeping its own board state for gameplay.

### SCENARIO 1: The second action returns state that includes the first move

**Scenario ID:** `UI-BE-001.1-S1`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model.

**GIVEN** an active game with the test layout in `UI-STORY-001-S1`\
**WHEN** a headless test submits the reveal and flag-toggle actions in order through the existing Game Logic interface\
**THEN** the first returned state contains the reveal, and the second contains both the existing reveal and the new flag. Both results are available without Tkinter or direct UI access to Board Management.

This verifies the sequence at the UI–Game Logic boundary. The individual reveal, flag, and cell-state rules remain in their approved bundles; no new API is required.

## UI-INFRA-001.1 — Verify the interaction on the local desktop

**Story ID:** UI-INFRA-001.1\
**Parent Story:** `UI-STORY-001`\
**Dependencies:** Reuses `BOARD-INFRA-001.1` for the headless Docker build-and-test environment and `BOARD-INFRA-001.4` for containerized application deployment; reuses `GAME-INFRA-001.1`–`GAME-INFRA-001.4` and `GAME-INFRA-002.2` for local runtime, in-memory state, event handling and diagnostics.\
**Architecture references:** `docs/architecture/07-deployment-view.md` — Runtime Structure; Relationship Between Application, Python Runtime, and Operating System; `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/11-risks-and-technical-debts.md` — TD-3: UI Not Covered by Automated Tests.

AS A developer\
I WANT to verify real mouse input and rendering in the existing desktop runtime\
SO THAT the UI event path is checked where it actually runs.

### SCENARIO 1: Exercise mixed mouse input in a local desktop session

**Scenario ID:** `UI-INFRA-001.1-S1`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model; `docs/architecture/07-deployment-view.md` — Runtime Structure; `docs/architecture/08-cross-cutting-concepts.md` — Testing.

**GIVEN** the local Tkinter application is running with a display and an in-memory game\
**WHEN** a tester performs the clicks in `UI-STORY-001-S1` using the desktop mouse\
**THEN** the existing Tkinter event loop delivers both clicks and the same application window shows their results in order, without restarting the process or using an external service.

**Infrastructure scope:** The BE sequence (`UI-BE-001.1-S1`) runs headlessly inside Docker via `docker run --rm kata-tests` (BOARD-INFRA-001.1). GUI verification is manual in both native and containerized desktop sessions (TD-3); use `BOARD-INFRA-001.4` for the containerized session. Reuse in-memory state, synchronous event handling, and existing diagnostics. No new persistent storage, messaging, monitoring, or GUI automation is required.

## Verification and coverage

- Check Original and FE behavior manually in native and containerized desktop sessions, using a rectangular test layout without adding a player configuration feature. Run the mixed-input check (`UI-INFRA-001.1-S1`) in both sessions. Inspect or trace the UI–Game Logic calls to verify action, coordinate, and filtering. Run the BE sequence with headless pytest.
- The new scenarios verify **FG-1, FG-2, FG-4, QU-2, QU-5**, and the active-game left-click case of **QR-2**. Reuse `GAME-STORY-001-S1/S2` for startup and New Game (**QU-1**, **QU-4**) and `GAME-FE-002.2-S1` for the loss display (**QU-3**). Revealed-cell right-click and post-game filtering are already covered by `GAME-FE-003.1-S2` and `GAME-FE-004.1-S1`.
- This bundle verifies which cell is shown and updated, not how each state is styled. Visual representation remains in `UI-STORY-002`.

---

# UI-STORY-002: Visual representation of cell states

**Story ID:** UI-STORY-002\
**Domain:** UI · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `UI-STORY-001`\
**Architecture references:** `docs/architecture/01-introduction-and-goals.md` — FG-5; `docs/architecture/05-building-block-view.md` — User Interface; `docs/architecture/06-runtime-view.md` — Scenarios 2–4; `docs/architecture/10-quality-requirements.md` — QU-2, QU-3, QU-5; `docs/architecture/12-glossary.md` — Cell, Flag, Adjacent Mine Count.

## Original story

AS A player\
I WANT to distinguish hidden, flagged, and revealed cells, read revealed mine counts, and recognize the final outcome\
SO THAT I can reason about the board without seeing information that should still be hidden.

### SCENARIO 1: A board in play shows distinct cell states without exposing hidden information

**Scenario ID:** `UI-STORY-002-S1`\
**Architecture references:** `docs/architecture/01-introduction-and-goals.md` — FG-5; `docs/architecture/06-runtime-view.md` — Scenarios 2 and 4; `docs/architecture/12-glossary.md` — Cell, Flag.

**GIVEN** a hidden 4-row × 5-column test board with mines at `(0,0)` and `(0,2)`\
**WHEN** the player reveals `(1,0)` and `(1,1)`, and flags `(0,2)` and `(1,2)`\
**THEN** the two revealed cells show counts of 1 and 2 respectively. Both flagged cells are visibly distinct from hidden, unflagged cells and from revealed cells. Neither the mine status nor any adjacent count is exposed for hidden or flagged cells.

## UI-FE-002.1 — Render cell states, counts, and mine visibility

**Story ID:** UI-FE-002.1\
**Parent Story:** `UI-STORY-002`\
**Dependencies:** `UI-FE-001.1`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — User Interface; `docs/architecture/06-runtime-view.md` — Scenarios 2–4; `docs/architecture/10-quality-requirements.md` — QU-2, QU-3, QU-5.

AS A player\
I WANT each cell to display the information allowed by the current game state\
SO THAT I can tell what is known during play and see where the mines were when I lose.

### SCENARIO 1: A revealed zero is distinguishable from an unrevealed cell

**Scenario ID:** `UI-FE-002.1-S1`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Scenario 2: Revealing a Safe Cell; `docs/architecture/12-glossary.md` — Adjacent Mine Count, Cascade Reveal.

**GIVEN** Game Logic returns a state containing a revealed zero-count safe cell and cells that are hidden or flagged\
**WHEN** the UI renders the state\
**THEN** the zero-count cell is identifiable as revealed and conveys zero adjacent mines. It cannot be mistaken for a hidden or flagged cell. A blank count is acceptable if the cell is visibly revealed and the blank unambiguously represents zero.

### SCENARIO 2: A flag does not mask a mine after a loss

**Scenario ID:** `UI-FE-002.1-S2`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Scenario 3: Revealing a Mine — Game Over; `docs/architecture/10-quality-requirements.md` — QU-3.

**GIVEN** Game Logic returns `LOST` after the player reveals the unflagged mine at `(0,0)` from `UI-STORY-002-S1`, where `(0,2)` was a flagged mine and `(1,2)` was a flagged safe cell\
**WHEN** the UI renders the final state\
**THEN** both mine positions are identifiable as mines, including the previously flagged mine. The flagged safe cell is not shown as a mine or as revealed, and the loss message appears in the same window.

## UI-BE-002.1 — Supply the final state needed to render mine visibility

**Story ID:** UI-BE-002.1\
**Parent Story:** `UI-STORY-002`\
**Dependencies:** Reuses `GAME-BE-002.3` and the existing Game Logic interface exercised by `UI-BE-001.1`.\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenario 3: Revealing a Mine — Game Over.

AS A developer\
I WANT the existing loss result to identify mines independently of flag status\
SO THAT the UI can display every mine without treating a flag as proof of a mine or looking up the board directly.

### SCENARIO 1: The loss result distinguishes a flagged mine from a flagged safe cell

**Scenario ID:** `UI-BE-002.1-S1`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenario 3: Revealing a Mine — Game Over.

**GIVEN** the active game state from `UI-STORY-002-S1`, with one mine and one safe cell flagged\
**WHEN** the existing Game Logic reveal action is applied to the unflagged mine\
**THEN** the result returned to the UI is `LOST` and identifies both mine positions, including the flagged mine, without identifying the flagged safe cell as a mine.

This adds coverage for flags in the existing loss result, not a new game rule or API.

## UI-INFRA-002.1 — Verify visual states in the desktop runtime

**Story ID:** UI-INFRA-002.1\
**Parent Story:** `UI-STORY-002`\
**Dependencies:** Reuses `UI-INFRA-001.1` for desktop verification, `BOARD-INFRA-001.4` for containerized application deployment, and `BOARD-INFRA-001.1` for the headless Docker build-and-test environment.\
**Architecture references:** `docs/architecture/07-deployment-view.md` — Runtime Structure; Relationship Between Application, Python Runtime, and Operating System; `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/11-risks-and-technical-debts.md` — TD-3: UI Not Covered by Automated Tests.

AS A developer\
I WANT to verify cell-state distinctions in the running desktop application\
SO THAT I can check what a player actually sees, not just the state returned by Game Logic.

### SCENARIO 1: Inspect active and final displays in one desktop session

**Scenario ID:** `UI-INFRA-002.1-S1`\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Scenario 3; Notes on the Runtime Model; `docs/architecture/08-cross-cutting-concepts.md` — Testing.

**GIVEN** the local Tkinter application is displaying the mixed board from `UI-STORY-002-S1`\
**WHEN** a tester inspects the active board and then reveals the unflagged mine\
**THEN** the same window shows the transition from concealed mines to visible mine positions and a loss message. The check uses the existing event loop and in-memory game, without restarting the process or requiring GUI automation or external services.

**Infrastructure scope:** The BE loss-result case (`UI-BE-002.1-S1`) runs headlessly inside Docker via `docker run --rm kata-tests` (BOARD-INFRA-001.1). Visual state verification is manual in both native and containerized desktop sessions (TD-3); use `BOARD-INFRA-001.4` for the containerized session. No new deployment, storage, event handling, or diagnostics are required.

## Verification and coverage

- Verify the Original, FE, and INFRA scenarios manually in native and containerized desktop sessions, including `UI-INFRA-002.1-S1` in each. Use headless pytest for the BE loss-result case.
- Reuse `GAME-FE-002.1-S1/S2` for ordinary and cascade reveal rendering, `GAME-FE-002.2-S1` and `GAME-FE-002.3-S1` for loss and win messages, and `GAME-FE-003.1-S1` for flag placement and removal. Keep the existing timing checks for **QU-2, QU-3, and QU-5**; this bundle adds checks for visual distinction and information visibility.
- No colors, icons, fonts, or layouts are prescribed. This bundle adds no mine-visibility rule for a win.
