# BOARD-STORY-001: Mine placement and adjacent mine count calculation

**Story ID:** BOARD-STORY-001
**Domain:** BOARD
**Priority:** Core
**Dependencies:** None

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5, Quality Goal 2 (Testability)
- docs/architecture/02-constraints.md — TC-1, TC-4, SC-1, SC-3
- docs/architecture/04-solution-strategy.md — The Kata as the Core
- docs/architecture/05-building-block-view.md — Board Management, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Separation of Concerns, Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-2, QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Board, Cell, Coding Dojo Minesweeper Kata, Safe Cell

## Original Story

AS A developer
I WANT Board Management to place mines on a grid and calculate the adjacent mine count for every safe cell
SO THAT the application has a correctly initialised board that Game Logic can use to drive gameplay.

### SCENARIO 1: Safe cell surrounded by multiple mines reports the correct count

**Scenario ID:** BOARD-STORY-001-S1

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5
- docs/architecture/02-constraints.md — SC-1
- docs/architecture/04-solution-strategy.md — The Kata as the Core
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Coding Dojo Minesweeper Kata

**GIVEN**
* A 3×3 board is initialised with mines at (0,0), (0,2) and (2,1).
* All remaining cells are safe.

**WHEN**
* Board Management calculates adjacent mine counts for all cells.

**THEN**
* The safe cell at (1,1) reports an adjacent mine count of 3.
* Every other safe cell reports a count matching the number of its mine-containing neighbours.
* No mine cell carries an adjacent mine count.

### SCENARIO 2: Safe cell with no mine neighbours reports zero

**Scenario ID:** BOARD-STORY-001-S2

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5
- docs/architecture/02-constraints.md — SC-1
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Cascade Reveal, Safe Cell

**GIVEN**
* A 5×5 board is initialised with all four mines at (3,3), (3,4), (4,3) and (4,4).

**WHEN**
* Board Management calculates adjacent mine counts for all cells.

**THEN**
* The safe cell at (0,0) reports an adjacent mine count of 0.
* The safe cell at (2,2) reports an adjacent mine count of 1.
* The safe cell at (2,3) reports an adjacent mine count of 2.
* The safe cell at (2,4) reports an adjacent mine count of 2.
* The safe cell at (3,2) reports an adjacent mine count of 2.
* No mine cell carries an adjacent mine count.

### SCENARIO 3: Corner and edge cells count only valid neighbours

**Scenario ID:** BOARD-STORY-001-S3

**Architecture References:**
- docs/architecture/02-constraints.md — SC-1
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count

**GIVEN**
* A 3×3 board is initialised with a mine at (0,0) only.

**WHEN**
* Board Management calculates adjacent mine counts for all cells.

**THEN**
* The edge cell at (0,1) reports a count of 1.
* The edge cell at (1,0) reports a count of 1.
* The inner cell at (1,1) reports a count of 1.
* The corner cell at (2,2) reports a count of 0.
* No IndexError, out-of-bounds access or position wrap-around occurs.

### SCENARIO 4: Board is created with the correct dimensions and mine count

**Scenario ID:** BOARD-STORY-001-S4

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 1: Starting a New Game
- docs/architecture/12-glossary.md — Board, Mine

**GIVEN**
* A board creation request specifies R rows, C columns and M mines, where M > 0 and M < R × C.

**WHEN**
* Board Management creates the board.

**THEN**
* The board contains exactly R rows and C columns.
* Exactly M cells are marked as mines, each at a distinct position.
* Every safe cell has a calculated adjacent mine count.
* All cells start in the hidden state.

---

## FE Sub-stories

**FE sub-stories are not applicable to BOARD-STORY-001.**

Board Management has no dependency on the User Interface and no presentation responsibility (docs/architecture/02-constraints.md — TC-4, SC-3; docs/architecture/05-building-block-view.md — Board Management). The dependency direction is strictly UI → Game Logic → Board Management; Board Management has no knowledge of the UI layer (docs/architecture/05-building-block-view.md — Relationships and Dependency Directions). The User Interface reads board state only through Game Logic, never directly from Board Management. Visual representation of cell states is covered by UI-STORY-001 and UI-STORY-002.

---

## BOARD-BE-001.1: Board initialisation and mine placement

**Story ID:** BOARD-BE-001.1
**Parent Story:** BOARD-STORY-001
**Dependencies:** None

**Architecture References:**
- docs/architecture/04-solution-strategy.md — The Kata as the Core
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 1: Starting a New Game
- docs/architecture/08-cross-cutting-concepts.md — Separation of Concerns
- docs/architecture/12-glossary.md — Board, Cell, Mine

AS A developer
I WANT Board Management to create a grid with the requested dimensions and place exactly the requested number of mines at distinct random positions
SO THAT every new game starts with a valid and correctly sized minefield.

### SCENARIO 1: Board created with correct dimensions and mine count

**Scenario ID:** BOARD-BE-001.1-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 1: Starting a New Game

**GIVEN**
* A board creation request specifies R rows, C columns and M mines, where M > 0 and M < R × C.

**WHEN**
* Board Management creates the board.

**THEN**
* The board has exactly R rows and C columns.
* Exactly M cells are marked as mines.
* The remaining R × C − M cells are safe.
* All cells start in the hidden state.

### SCENARIO 2: All mine positions are distinct

**Scenario ID:** BOARD-BE-001.1-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/12-glossary.md — Mine, Board

**GIVEN**
* A board creation request specifies a valid grid size and mine count M.

**WHEN**
* Board Management places mines.

**THEN**
* No two mines share the same cell position.
* The total mine count is exactly M.

---

## BOARD-BE-001.2: Adjacent mine count calculation

**Story ID:** BOARD-BE-001.2
**Parent Story:** BOARD-STORY-001
**Dependencies:** BOARD-BE-001.1

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5, Quality Goal 2 (Testability)
- docs/architecture/02-constraints.md — SC-1
- docs/architecture/04-solution-strategy.md — The Kata as the Core
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-2, QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Coding Dojo Minesweeper Kata, Safe Cell

AS A developer
I WANT Board Management to calculate the number of mine-containing neighbours for every safe cell after mine placement
SO THAT Game Logic has correct counts to drive reveal and cascade reveal behaviour.

### SCENARIO 1: Correct count for a fully enclosed safe cell

**Scenario ID:** BOARD-BE-001.2-S1

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5
- docs/architecture/02-constraints.md — SC-1
- docs/architecture/04-solution-strategy.md — The Kata as the Core
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QT-2, QR-3

**GIVEN**
* A 3×3 board has mines at (0,0), (0,2) and (2,1).
* Mine placement has completed.

**WHEN**
* Board Management calculates the adjacent mine count for the safe cell at (1,1).

**THEN**
* The count for (1,1) is 3.

### SCENARIO 2: Correct count of zero for an isolated safe cell

**Scenario ID:** BOARD-BE-001.2-S2

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-5
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Cascade Reveal

**GIVEN**
* A 5×5 board has mines at (3,3), (3,4), (4,3) and (4,4).
* Mine placement has completed.

**WHEN**
* Board Management calculates the adjacent mine count for the safe cell at (0,0).

**THEN**
* The count for (0,0) is 0.

### SCENARIO 3: Corner and edge cells examine only valid neighbours

**Scenario ID:** BOARD-BE-001.2-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3

**GIVEN**
* A 3×3 board has a mine at (0,0) only.
* Mine placement has completed.

**WHEN**
* Board Management calculates adjacent mine counts for all cells.

**THEN**
* (0,1) reports 1.
* (1,0) reports 1.
* (1,1) reports 1.
* (2,2) reports 0.
* No IndexError or position wrap-around occurs during the calculation.

### SCENARIO 4: Mine cell is distinguishable from a zero-count safe cell

**Scenario ID:** BOARD-BE-001.2-S4

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/10-quality-requirements.md — QR-3
- docs/architecture/12-glossary.md — Adjacent Mine Count, Mine, Safe Cell

**GIVEN**
* A 3×3 board has a mine at (0,0) only.
* Mine placement and count calculation have completed.
* The safe cell at (2,2) has an adjacent mine count of 0.

**WHEN**
* The cell states of the mine cell at (0,0) and the safe cell at (2,2) are compared.

**THEN**
* The mine cell at (0,0) and the safe cell at (2,2) are unambiguously distinguishable through their observable cell states.
* The mine cell at (0,0) is not identified as a safe cell with a zero adjacent count.

**Implementation decision:** The exact internal representation of a mine cell's adjacent count field — None, a sentinel value, or inaccessible — is to be confirmed during implementation. The requirement is that a mine cell cannot be mistaken for a zero-count safe cell through the interface used by Game Logic.

---

## BOARD-INFRA-001.1: Docker build, dependency installation and automated test execution

**Story ID:** BOARD-INFRA-001.1
**Parent Story:** BOARD-STORY-001
**Dependencies:** None

**Architecture References:**
- docs/architecture/02-constraints.md — TC-1, TC-4, SC-3
- docs/architecture/05-building-block-view.md — Board Management, Testability and Maintainability
- docs/architecture/07-deployment-view.md — Deployment Environment
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-2
- docs/architecture/11-risks-and-technical-debts.md — R-1: Component Boundary Erosion, R-2: Tkinter Desktop Environment Dependency

AS A developer
I WANT a Docker image that installs project dependencies and runs the full automated test suite headlessly
SO THAT every story's tests can be verified reproducibly on any machine and in CI without a graphical display.

> **Shared infrastructure.** This sub-story defines the Docker build-and-test environment for the entire project. All other INFRA sub-stories that require automated test execution reference this story rather than repeating these requirements.

### SCENARIO 1: Docker image builds successfully from the project Dockerfile

**Scenario ID:** BOARD-INFRA-001.1-S1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-1
- docs/architecture/07-deployment-view.md — Deployment Environment

**GIVEN**
* Docker is installed on the developer's machine.
* The repository contains the project `Dockerfile` (using `python:3.12-slim`), `requirements.txt`, `src/`, and `tests/` at the workspace root.

**WHEN**
* The developer runs `docker build -t kata-tests .`

**THEN**
* The image builds without error.
* `pytest` and all packages listed in `requirements.txt` are installed inside the image.
* The `src/` and `tests/` directories are present inside the image at `/app/src` and `/app/tests`.

### SCENARIO 2: Automated tests run headlessly inside Docker with exit code 0

**Scenario ID:** BOARD-INFRA-001.1-S2

**Architecture References:**
- docs/architecture/02-constraints.md — TC-4
- docs/architecture/05-building-block-view.md — Board Management, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-2

**GIVEN**
* The `kata-tests` Docker image has been built successfully (BOARD-INFRA-001.1-S1).
* No display environment is available inside the container.

**WHEN**
* The developer runs `docker run --rm kata-tests`

**THEN**
* pytest discovers and executes tests under `tests/`.
* All Board Management tests (mine placement, adjacent count calculation) pass.
* No Tkinter window is opened and no display-related error is raised.
* The container exits with return code 0.
* An empty test suite (pytest exit code 5) is not treated as a passing run.

### SCENARIO 3: GitHub Actions CI builds the image and runs the tests on every qualifying push or pull request

**Scenario ID:** BOARD-INFRA-001.1-S3

**Architecture References:**
- docs/architecture/02-constraints.md — TC-1
- docs/architecture/08-cross-cutting-concepts.md — Testing

**GIVEN**
* The `.github/workflows/ci.yml` workflow is present with the triggers and path filters defined in that file.

**WHEN**
* A developer pushes a qualifying commit or opens a qualifying pull request.

**THEN**
* The CI pipeline executes `docker build -t kata-tests .` followed by `docker run --rm kata-tests`.
* The pipeline reports success only when the container exits with return code 0.
* A failing test or a build error causes the pipeline to report failure.

---

## BOARD-INFRA-001.2: In-memory board state

**Story ID:** BOARD-INFRA-001.2
**Parent Story:** BOARD-STORY-001
**Dependencies:** None

**Architecture References:**
- docs/architecture/02-constraints.md — TC-3, TC-6, SC-4
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/07-deployment-view.md — Why No External Infrastructure Is Required
- docs/architecture/09-architecture-decisions.md — ADR-001: Python and Tkinter for Minesweeper
- docs/architecture/12-glossary.md — Board, Cell

AS A developer
I WANT the board grid, mine positions and adjacent counts to exist only within the running Python process
SO THAT Board Management operates without any file system, database or external storage.

### SCENARIO 1: Board state is held in memory during a session

**Scenario ID:** BOARD-INFRA-001.2-S1

**Architecture References:**
- docs/architecture/02-constraints.md — SC-4
- docs/architecture/07-deployment-view.md — Why No External Infrastructure Is Required
- docs/architecture/09-architecture-decisions.md — ADR-001: Python and Tkinter for Minesweeper

**GIVEN**
* The application is running.
* No database or persistent file storage exists for board data.

**WHEN**
* Board Management creates and populates a board.

**THEN**
* All cell states, mine positions and adjacent counts are accessible in memory.
* No board data is written to disk.
* No database connection is opened.

### SCENARIO 2: Board state is not restored after the process exits

**Scenario ID:** BOARD-INFRA-001.2-S2

**Architecture References:**
- docs/architecture/02-constraints.md — SC-4
- docs/architecture/07-deployment-view.md — Why No External Infrastructure Is Required
- docs/architecture/09-architecture-decisions.md — ADR-001: Python and Tkinter for Minesweeper

**GIVEN**
* A board has been created and populated in a running application session.

**WHEN**
* The player closes the application, terminating the Python process, and then relaunches the application.

**THEN**
* No board state from the previous session is restored.
* Board Management initialises a new board from scratch.
* No board data file or database entry exists from the previous session.

**Data store note:** Persistent storage is architecturally excluded (docs/architecture/02-constraints.md — SC-4; docs/architecture/09-architecture-decisions.md — ADR-001). This sub-story documents the data store infrastructure category for BOARD-STORY-001. It is distinct from GAME-INFRA-001.2, which covers game session state managed by Game Logic.

---

## BOARD-INFRA-001.3: Development diagnostics for Board Management

**Story ID:** BOARD-INFRA-001.3
**Parent Story:** BOARD-STORY-001
**Dependencies:** None

**Architecture References:**
- docs/architecture/08-cross-cutting-concepts.md — Logging, Error Handling

AS A developer
I WANT local diagnostic output from Board Management during development
SO THAT initialisation problems surface without an external monitoring service.

### SCENARIO 1: Successful board creation produces a diagnostic message

**Scenario ID:** BOARD-INFRA-001.3-S1

**Architecture References:**
- docs/architecture/08-cross-cutting-concepts.md — Logging

**GIVEN**
* Local development diagnostics are enabled.

**WHEN**
* Board Management successfully creates a board.

**THEN**
* A diagnostic message indicating successful board creation is available in the local console.
* No external monitoring service or log file is required.

**Project-specific decision:** Emitting a diagnostic message on successful board creation is an approved development practice, not an explicit architectural requirement. The specific message content and format are implementation decisions. Python's built-in `logging` module or print statements are consistent with the approach documented in docs/architecture/08-cross-cutting-concepts.md — Logging and established in GAME-STORY-001.

### SCENARIO 2: An unhandled internal error surfaces as an exception

**Scenario ID:** BOARD-INFRA-001.3-S2

**Architecture References:**
- docs/architecture/08-cross-cutting-concepts.md — Error Handling

**GIVEN**
* An internal programming error is introduced in Board Management during development for verification purposes.

**WHEN**
* Board Management encounters the error condition.

**THEN**
* An exception is raised and propagates to the caller.
* The exception is not silently suppressed.
* No external error-reporting service is required.

**Event handling note:** Board Management has no event-driven or asynchronous responsibilities. All interactions are synchronous method calls from Game Logic (docs/architecture/06-runtime-view.md — Notes on the Runtime Model). The event handling infrastructure category does not apply to this story. Application-level event handling is covered by GAME-INFRA-001.3.

---

## BOARD-INFRA-001.4: Local Docker deployment of the playable application

**Story ID:** BOARD-INFRA-001.4
**Parent Story:** BOARD-STORY-001
**Verification prerequisite:** An integrated Tkinter application. This is not a prerequisite for implementing or testing Board Management in isolation.
**Scenario status (S1–S4):** Approved requirements; all four scenarios are not implemented and not verified.

**Architecture References:**
- docs/architecture/02-constraints.md — TC-2, TC-3, TC-6, TC-7, SC-4
- docs/architecture/07-deployment-view.md — Runtime Structure, Starting the Application
- docs/architecture/09-architecture-decisions.md — ADR-001, ADR-002

**Course requirement:** [Module 6](https://github.com/LabSoft-AI/Agentic-SDLC-Software-Factory-2026-11-16/blob/main/modules/module-6-project/README.md) requires the playable kata to work via `docker build` and `docker run`.

AS A player
I WANT to build and run Minesweeper locally in Docker on the Ubuntu/XWayland verification target
SO THAT I can play the Tkinter game on my desktop without runtime networking or external services.

**Shared infrastructure:** This sub-story defines application deployment for the project. BOARD-INFRA-001.1 remains the separate shared headless Docker test and CI requirement.

### SCENARIO 1: Build the application image

**Scenario ID:** BOARD-INFRA-001.4-S1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-7
- docs/architecture/07-deployment-view.md — Starting the Application
- docs/architecture/09-architecture-decisions.md — ADR-002

**GIVEN**
* Docker is available and the project documents its application build and run commands.

**WHEN**
* The developer runs the documented `docker build` command.

**THEN**
* The build succeeds and produces the application image used by the documented `docker run` command.
* Building the `kata-tests` image alone does not satisfy this check.

### SCENARIO 2: Play the containerized game on the host desktop

**Scenario ID:** BOARD-INFRA-001.4-S2

**Architecture References:**
- docs/architecture/02-constraints.md — TC-2, TC-3, TC-6, TC-7, SC-4
- docs/architecture/07-deployment-view.md — Runtime Structure
- docs/architecture/09-architecture-decisions.md — ADR-002

**GIVEN**
* The application image is available on an Ubuntu desktop with XWayland.
* The required local display socket and narrowly provisioned authorization are available.

**WHEN**
* The player uses the documented `docker run` command and clicks an actionable cell.

**THEN**
* The actual Tkinter application opens on the host and visibly responds to the click.
* The application runs as non-root in a single Python process inside the container and keeps game state in memory.
* Docker networking is disabled; there are no published ports, privileged mode, host IPC sharing, or host networking.
* Display access is authenticated without unrestricted `xhost` access, and display credentials are absent from the image and logs.

### SCENARIO 3: Close the window and exit the container

**Scenario ID:** BOARD-INFRA-001.4-S3

**Architecture References:**
- docs/architecture/07-deployment-view.md — Starting the Application
- docs/architecture/09-architecture-decisions.md — ADR-002, Consequences and Limitations

**GIVEN**
* The playable window is open from the application container.

**WHEN**
* The player closes the window.

**THEN**
* The application container stops without a separate stop command.

### SCENARIO 4: Fail without authorized display access

**Scenario ID:** BOARD-INFRA-001.4-S4

**Architecture References:**
- docs/architecture/02-constraints.md — TC-7
- docs/architecture/09-architecture-decisions.md — ADR-002, Decision and Consequences and Limitations

**GIVEN**
* The local display socket is unavailable or valid display authorization is missing; check each separately.

**WHEN**
* The tester attempts the documented container launch.

**THEN**
* Startup fails without opening a playable window or leaving the application container running.
* Host display access controls remain unchanged.

---

## Verification Approach

- **Original story scenarios:** verified by confirming that BE unit test results cover the stated grid fixtures, combined with end-to-end manual confirmation that the application initialises and displays a correct board.
- **BE scenarios:** automated pytest unit tests using fixed mine layouts. No GUI required. Tests supply specific grid fixtures and assert exact adjacent counts, mine positions, cell dimensions and cell states (docs/architecture/10-quality-requirements.md — QT-1, QT-2, QR-3).
- **INFRA-001.1:** automated — build the Docker image with `docker build -t kata-tests .` and run `docker run --rm kata-tests`; confirm exit code 0 with no Tkinter errors. The GitHub Actions CI pipeline verifies the same two steps on every qualifying push or pull request.
- **INFRA-001.2-S1:** automated assertion that no board data is written to disk during a session. Architectural inspection confirms the absence of persistence calls.
- **INFRA-001.2-S2:** manual verification that relaunching the application starts with a fresh board and no residual data file from the previous session.
- **INFRA-001.3-S1:** development-time verification that a diagnostic message appears in the console for a successful board creation.
- **INFRA-001.3-S2:** development-time verification that an injected error propagates as an unsuppressed exception.
- **INFRA-001.4-S1:** scriptable application image build check, separate from the existing headless test and CI checks.
- **INFRA-001.4-S2:** manual play on Ubuntu with XWayland, plus inspection of the running container, launch configuration, image, and logs.
- **INFRA-001.4-S3:** manual window close and Docker status check.
- **INFRA-001.4-S4:** manual negative checks on the target desktop, with container status and host access settings inspected.

---

## Project-specific Decisions

- Mine placement uses Python's standard library random module or equivalent. The specific randomisation method is an implementation decision, not an architecture requirement.
- The representation of a mine cell's adjacent count field (None, sentinel value, or inaccessible) is an implementation decision to be confirmed during development. The architectural requirement is unambiguous distinguishability from a zero-count safe cell (docs/architecture/12-glossary.md — Adjacent Mine Count, Safe Cell).
- Emitting a diagnostic message on successful board creation is an approved project-specific development practice. The message content and format are implementation decisions.
- Shared Docker application deployment is defined in BOARD-INFRA-001.4. Native runtime and in-memory game state remain covered by GAME-INFRA-001.1 and GAME-INFRA-001.2.
- The event handling infrastructure category does not apply. Board Management has no event-driven responsibilities.
- Grid parameter validation (mine count zero, mine count equals or exceeds total cell count) is assigned to Game Logic by the architecture (docs/architecture/11-risks-and-technical-debts.md — R-4: No Input Sanitisation for Grid Parameters). That requirement will be covered by the appropriate GAME story.

---

## Bundle Summary

| Item | Count |
|---|---|
| Original stories | 1 |
| FE sub-stories | 0 (not applicable — reason stated) |
| BE sub-stories | 2 |
| INFRA sub-stories | 4 |
| Total scenarios | 21 |

Scenario breakdown: 4 original + 2 (BOARD-BE-001.1) + 4 (BOARD-BE-001.2) + 3 (BOARD-INFRA-001.1) + 2 (BOARD-INFRA-001.2) + 2 (BOARD-INFRA-001.3) + 4 (BOARD-INFRA-001.4) = 21.

---

# BOARD-STORY-002: Cell state management

**Story ID:** BOARD-STORY-002
**Domain:** BOARD
**Priority:** Supporting
**Dependencies:** BOARD-STORY-001

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/08-cross-cutting-concepts.md — Separation of Concerns, Input Validation
- docs/architecture/12-glossary.md — Cell, Flag, Reveal
- docs/architecture/diagrams/seq-flag-cell.puml
- docs/architecture/diagrams/seq-reveal-safe.puml

## Original Story

AS A developer
I WANT Board Management to record and return the current state of each cell — hidden, revealed or flagged — accurately
SO THAT Game Logic can read cell state and update it in response to player actions.

### SCENARIO 1: A newly created board has all cells in the hidden state

**Scenario ID:** BOARD-STORY-002-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/12-glossary.md — Cell

**GIVEN**
* A 3×3 board has been created with a valid mine count.

**WHEN**
* Every cell on the board is queried for its state.

**THEN**
* Every cell reports a state of hidden.
* No cell reports a state of revealed or flagged.

### SCENARIO 2: Marking a hidden cell as revealed changes its state to revealed

**Scenario ID:** BOARD-STORY-002-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/12-glossary.md — Cell, Reveal
- docs/architecture/diagrams/seq-reveal-safe.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (0,0) is hidden.

**WHEN**
* Board Management marks the cell at (0,0) as revealed.

**THEN**
* The cell at (0,0) reports a state of revealed.
* No other cell state is changed.

### SCENARIO 3: Marking a hidden cell as flagged changes its state to flagged

**Scenario ID:** BOARD-STORY-002-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/12-glossary.md — Cell, Flag
- docs/architecture/diagrams/seq-flag-cell.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (1,2) is hidden.

**WHEN**
* Board Management marks the cell at (1,2) as flagged.

**THEN**
* The cell at (1,2) reports a state of flagged.
* No other cell state is changed.

### SCENARIO 4: Clearing a flag on a flagged cell returns it to hidden

**Scenario ID:** BOARD-STORY-002-S4

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/12-glossary.md — Cell, Flag
- docs/architecture/diagrams/seq-flag-cell.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (1,2) is flagged.

**WHEN**
* Board Management clears the flag on the cell at (1,2).

**THEN**
* The cell at (1,2) reports a state of hidden.
* No other cell state is changed.

### SCENARIO 5: Cell states are mutually exclusive

**Scenario ID:** BOARD-STORY-002-S5

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/12-glossary.md — Cell

**GIVEN**
* A 3×3 board has been created.
* Board Management has marked (0,0) as revealed, (0,1) as flagged, and (0,2) remains hidden.

**WHEN**
* Each of those three cells is queried for its state.

**THEN**
* (0,0) reports exactly the state revealed and not flagged or hidden.
* (0,1) reports exactly the state flagged and not revealed or hidden.
* (0,2) reports exactly the state hidden and not revealed or flagged.

---

## FE Sub-stories

**FE sub-stories are not applicable to BOARD-STORY-002.**

Board Management has no dependency on the User Interface and no presentation responsibility (docs/architecture/02-constraints.md — TC-4, SC-3; docs/architecture/05-building-block-view.md — Board Management). Cell state is read by the UI only through Game Logic. Visual representation of cell states is covered by UI-STORY-001 and UI-STORY-002.

---

## BOARD-BE-002.1: Cell state read and write operations

**Story ID:** BOARD-BE-002.1
**Parent Story:** BOARD-STORY-002
**Dependencies:** BOARD-STORY-001

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/08-cross-cutting-concepts.md — Separation of Concerns, Input Validation, Testing
- docs/architecture/12-glossary.md — Cell, Flag, Reveal
- docs/architecture/diagrams/seq-reveal-safe.puml
- docs/architecture/diagrams/seq-flag-cell.puml

AS A developer
I WANT Board Management to expose operations that mark a cell as revealed, mark a cell as flagged, and clear a flag on a cell
SO THAT Game Logic can update individual cell states as it processes player actions.

**Architecture note:** Board Management stores and returns cell state as instructed by Game Logic. It does not decide whether a player action is permitted — that responsibility belongs to Game Logic and the User Interface (docs/architecture/08-cross-cutting-concepts.md — Input Validation, Separation of Concerns). These scenarios verify the storage operations in isolation, not the game rules that govern when they are called.

### SCENARIO 1: Marking a hidden cell as revealed

**Scenario ID:** BOARD-BE-002.1-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/diagrams/seq-reveal-safe.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (0,0) is hidden.
* No Tkinter window is open.

**WHEN**
* Board Management marks the cell at (0,0) as revealed.

**THEN**
* The cell at (0,0) reports a state of revealed.
* No other cell state is changed.

### SCENARIO 2: Marking a hidden cell as flagged

**Scenario ID:** BOARD-BE-002.1-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/diagrams/seq-flag-cell.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (1,2) is hidden.
* No Tkinter window is open.

**WHEN**
* Board Management marks the cell at (1,2) as flagged.

**THEN**
* The cell at (1,2) reports a state of flagged.
* No other cell state is changed.

### SCENARIO 3: Clearing a flag returns the cell to hidden

**Scenario ID:** BOARD-BE-002.1-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/06-runtime-view.md — Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/diagrams/seq-flag-cell.puml

**GIVEN**
* A 3×3 board has been created.
* The cell at (1,2) is flagged.
* No Tkinter window is open.

**WHEN**
* Board Management clears the flag on the cell at (1,2).

**THEN**
* The cell at (1,2) reports a state of hidden.
* No other cell state is changed.

### SCENARIO 4: Querying any cell on a new board returns hidden

**Scenario ID:** BOARD-BE-002.1-S4

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/12-glossary.md — Cell

**GIVEN**
* A 3×3 board has been created with a valid mine count.
* No state-change operations have been performed.
* No Tkinter window is open.

**WHEN**
* Every cell on the board is queried for its state.

**THEN**
* Every cell reports a state of hidden.
* No cell reports revealed or flagged.

### SCENARIO 5: Cell states are mutually exclusive after a sequence of operations

**Scenario ID:** BOARD-BE-002.1-S5

**Architecture References:**
- docs/architecture/05-building-block-view.md — Board Management
- docs/architecture/12-glossary.md — Cell

**GIVEN**
* A 3×3 board has been created.
* Board Management has marked (0,0) as revealed, (0,1) as flagged, and (0,2) remains hidden.
* No Tkinter window is open.

**WHEN**
* Each of those three cells is queried for its state.

**THEN**
* (0,0) reports exactly revealed and not flagged or hidden.
* (0,1) reports exactly flagged and not revealed or hidden.
* (0,2) reports exactly hidden and not revealed or flagged.

---

## BOARD-INFRA-002.1: Headless test execution for cell state operations inside Docker

**Story ID:** BOARD-INFRA-002.1
**Parent Story:** BOARD-STORY-002
**Dependencies:** BOARD-INFRA-001.1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-4
- docs/architecture/05-building-block-view.md — Board Management, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1

AS A developer
I WANT the Board Management cell state tests to run headlessly inside Docker alongside the rest of the test suite
SO THAT cell state operations are verified in the same reproducible environment used for all automated tests.

### SCENARIO 1: Cell state tests pass inside the Docker container without a graphical display

**Scenario ID:** BOARD-INFRA-002.1-S1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-4
- docs/architecture/05-building-block-view.md — Board Management, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1

**GIVEN**
* The `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1.
* No display environment is available inside the container.

**WHEN**
* The developer runs `docker run --rm kata-tests`

**THEN**
* pytest discovers and executes the Board Management cell state tests under `tests/`.
* All cell state tests execute and pass.
* No Tkinter window is opened and no display-related error is raised.
* The container exits with return code 0.

**Deployment note:** The Docker build-and-test environment is defined in BOARD-INFRA-001.1. This sub-story does not re-specify it. It confirms that the cell state scenarios in BOARD-STORY-002 are exercisable headlessly, consistent with TC-4 and QT-1. In-memory board state and development diagnostics infrastructure are shared with GAME-INFRA-001.2 and BOARD-INFRA-001.3 respectively; this sub-story does not re-specify those either.

**Event handling note:** Board Management has no event-driven or asynchronous responsibilities. All cell state operations are synchronous method calls from Game Logic (docs/architecture/06-runtime-view.md — Notes on the Runtime Model). The event handling and monitoring infrastructure categories do not introduce new requirements for this story beyond what is already established in BOARD-INFRA-001.3.

---

## Verification Approach

- **Original story scenarios:** verified through component-level pytest tests that exercise the Board Management interface directly, without a GUI. Acceptance of the original story is established when the corresponding BE unit tests pass, confirming that Board Management stores and returns cell state correctly.
- **BE scenarios:** automated pytest unit tests without a GUI. Tests create a board, apply state-change operations and assert exact cell states using the Board Management interface (docs/architecture/10-quality-requirements.md — QT-1).
- **INFRA-002.1:** automated — run `docker run --rm kata-tests` after building per BOARD-INFRA-001.1 and confirm exit code 0 with no Tkinter errors.

---

## Project-specific Decisions

- The exact representation of cell state — an enum, a set of boolean attributes, a string constant, or another form — is an implementation decision to be confirmed during development. The requirement is that the three states (hidden, revealed, flagged) are mutually exclusive and unambiguously distinguishable.
- No deployment, runtime, storage or messaging infrastructure beyond what is established in existing approved BOARD and GAME INFRA sub-stories is introduced by this story.
- The event handling and monitoring infrastructure categories do not apply. Board Management has no event-driven responsibilities, and no new diagnostic behaviour specific to cell state operations is required beyond what is established in BOARD-INFRA-001.3.

---

## Bundle Summary

| Item | Count |
|---|---|
| Original stories | 1 |
| FE sub-stories | 0 (not applicable — reason stated) |
| BE sub-stories | 1 |
| INFRA sub-stories | 1 |
| Total scenarios | 11 |

Scenario breakdown: 5 original + 5 (BOARD-BE-002.1) + 1 (BOARD-INFRA-002.1) = 11.

---

# BOARD-STORY-003: Board coordinate and bounds validation

**Story ID:** BOARD-STORY-003\
**Domain:** BOARD · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `BOARD-STORY-001`\
**Verification prerequisite:** `BOARD-STORY-002` supplies the existing cell-state operations used in mutation checks.

**Architecture References:**
- `docs/architecture/05-building-block-view.md` — Board Management; Relationships and Dependency Directions
- `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling
- `docs/architecture/12-glossary.md` — Board; Cell

## Original Story

AS A developer\
I WANT Board Management to accept in-bounds cell coordinates and reject out-of-bounds internal access\
SO THAT a caller mistake is detected instead of silently reading or changing the wrong cell.

### SCENARIO 1: Valid coordinates address the intended cell

**Scenario ID:** `BOARD-STORY-003-S1`\
**Architecture References:** `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation.

**GIVEN** an initialized board with known cell data and a valid interior, edge, or corner coordinate\
**WHEN** an internal caller reads the cell or requests an applicable cell-state update\
**THEN** the read returns data for the addressed cell, and an update changes only that cell as requested. Neither operation raises a bounds exception.

### SCENARIO 2: Invalid internal access fails without changing the board

**Scenario ID:** `BOARD-STORY-003-S2`\
**Architecture References:** `docs/architecture/05-building-block-view.md` — Board Management; `docs/architecture/08-cross-cutting-concepts.md` — Error Handling.

**GIVEN** an initialized board with known state and an out-of-bounds row, column, or both\
**WHEN** an internal caller attempts a cell read or update at that coordinate\
**THEN** the caller receives an exception, no cell data is returned for an invalid read, and an invalid update leaves the board unchanged.

## FE — Not applicable

The UI continues to translate and filter player events and never calls Board Management directly. Game Logic checks that actions are applicable and ensures coordinates are valid before calling Board Management. Board Management checks its own grid bounds; it does not interpret player input or decide whether moves are legal. Exceptions here indicate internal programming errors, not ordinary ignored player actions. No UI feedback or new API is required (`docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling).

## BOARD-BE-003.1 — Enforce bounds on existing cell access

**Story ID:** BOARD-BE-003.1\
**Parent Story:** `BOARD-STORY-003`\
**Dependencies:** `BOARD-STORY-001`\
**Verification prerequisite:** `BOARD-BE-002.1` supplies the cell-state operations exercised in the mutation cases.\
**Architecture References:** `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling; `docs/architecture/diagrams/seq-reveal-safe.puml`; `docs/architecture/diagrams/seq-flag-cell.puml`.

AS A developer\
I WANT existing cell reads and updates to respect the current board’s row and column limits\
SO THAT an invalid coordinate cannot be treated as another cell.

### SCENARIO 1: First and last rows and columns are valid

**Scenario ID:** `BOARD-BE-003.1-S1`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/12-glossary.md` — Board; Cell.

**GIVEN** an initialized 3-row × 5-column board with known cell data\
**WHEN** existing cell reads and applicable updates are exercised independently at `(0,0)`, `(0,4)`, `(2,0)`, `(2,4)`, `(0,2)`, `(2,2)`, `(1,0)`, `(1,4)`, and `(1,3)`\
**THEN** each read returns the expected cell data, and each update changes only the addressed cell to the requested state without a bounds exception.

### SCENARIO 2: Invalid reads raise rather than returning a different cell

**Scenario ID:** `BOARD-BE-003.1-S2`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Error Handling.

**GIVEN** an initialized 3-row × 5-column board\
**WHEN** a cell read is attempted separately for each `(row, column)` case: negative row `(-1,2)`, negative column `(1,-1)`, row at the limit `(3,2)`, column at the limit `(1,5)`, row beyond the limit `(4,2)`, column beyond the limit `(1,6)`, and both axes invalid `(-1,5)`\
**THEN** each call raises an exception to the caller rather than returning a cell through wraparound or any other substitution. No exception class or message is prescribed.

### SCENARIO 3: Invalid updates leave the entire board unchanged

**Scenario ID:** `BOARD-BE-003.1-S3`\
**Architecture References:** `docs/architecture/05-building-block-view.md` — Board Management; Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Error Handling.

**GIVEN** an initialized 3-row × 5-column board with known dimensions, mine positions, safe-cell counts, and a mix of hidden, revealed, and flagged cells\
**WHEN** each existing update (mark revealed, mark flagged, clear flag) is attempted independently for every invalid coordinate in `BOARD-BE-003.1-S2`\
**THEN** each call raises an exception, and a before-and-after comparison confirms that dimensions, mine positions, safe-cell counts, and every cell’s state are unchanged.

## BOARD-INFRA-003.1 — Verify bounds failures headlessly inside Docker

**Story ID:** BOARD-INFRA-003.1\
**Parent Story:** `BOARD-STORY-003`\
**Dependencies:** `BOARD-BE-003.1`; reuses `BOARD-INFRA-001.1`, `BOARD-INFRA-001.2`, and `BOARD-INFRA-001.3`.\
**Architecture References:** `docs/architecture/02-constraints.md` — TC-4, SC-4; `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model; `docs/architecture/07-deployment-view.md` — Runtime Structure; Why No External Infrastructure Is Required; `docs/architecture/08-cross-cutting-concepts.md` — Testing; Error Handling; Logging; `docs/architecture/10-quality-requirements.md` — QT-1.

AS A developer\
I WANT bounds-failure tests to run headlessly inside Docker alongside the rest of the test suite\
SO THAT internal coordinate errors can be reproduced in the same reproducible environment used for all automated tests.

### SCENARIO 1: Bounds tests run headlessly inside the Docker container

**Scenario ID:** `BOARD-INFRA-003.1-S1`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/10-quality-requirements.md` — QT-1.

**GIVEN** the `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1 and no display environment is available inside the container\
**WHEN** the developer runs `docker run --rm kata-tests`\
**THEN** all bounds cases execute and pass without opening a Tkinter window or requiring persistent storage.

**Deployment note:** The Docker build-and-test environment is defined in BOARD-INFRA-001.1. This sub-story does not re-specify it.

### SCENARIO 2: An uncaught bounds failure is visible locally

**Scenario ID:** `BOARD-INFRA-003.1-S2`\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model; `docs/architecture/08-cross-cutting-concepts.md` — Error Handling; Logging.

**GIVEN** a local development run with an initialized in-memory board and no handler intercepting the exception\
**WHEN** an internal caller accesses an out-of-bounds coordinate through an existing synchronous Board operation\
**THEN** the Python process terminates with a local traceback and requires no external reporting service.

## Verification and traceability

- Use headless pytest with fixed rectangular fixtures for the Original and BE scenarios. Compare observable board state after each rejected mutation. Inspect the call paths to confirm that Game Logic supplies valid coordinates and that the UI never calls Board Management directly.
- The INFRA scenarios reuse the local runtime, in-memory storage, and exception diagnostics. Calls are synchronous; no new event handling, persistence, or monitoring infrastructure is needed.
- **Direct coverage:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation and Error Handling for grid bounds; `docs/architecture/10-quality-requirements.md` — QT-1 for this bundle’s tests. **Indirect coverage:** bounds protection supports reveal and flagging (`docs/architecture/01-introduction-and-goals.md` — FG-2 and FG-4) and session reliability (`docs/architecture/10-quality-requirements.md` — QR-1). Direct QR-1 verification requires playing from startup to a win or loss and observing no crashes, freezes, or incorrect displayed cell states throughout. It is not established by these tests.
- **Scope clarification:** `docs/architecture/11-risks-and-technical-debts.md` — R-4 concerns grid dimensions and mine count at setup, not cell coordinates. It remains a Game Logic responsibility and is not verified here.
