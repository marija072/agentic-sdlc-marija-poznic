# GAME-STORY-001: New game initialisation and restart

**Story ID:** GAME-STORY-001
**Domain:** GAME
**Priority:** Core
**Dependency:** BOARD-STORY-001

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-1, FG-8
- docs/architecture/06-runtime-view.md — Scenario 1
- docs/architecture/08-cross-cutting-concepts.md — Configuration
- docs/architecture/10-quality-requirements.md — QU-1, QU-4
- docs/architecture/diagrams/seq-new-game.puml

## Original Story

AS A player
I WANT to start a new game with default grid dimensions
and mine count, and to restart after a win or loss
SO THAT I have a fresh board ready to play without
restarting the application.

### SCENARIO 1: Start the application

**Scenario ID:** GAME-STORY-001-S1

**Architecture References:**
- Chapter 1 — FG-1
- Chapter 6 — Scenario 1
- Chapter 8 — Configuration
- Chapter 10 — QU-1

**GIVEN**
* Python with Tkinter support is installed.
* The Minesweeper application is not running.

**WHEN**
* The player launches the application.

**THEN**
* The game window opens.
* A complete rectangular minefield grid is displayed
  within two seconds of the process starting.
* The grid has the default dimensions.
* All cells are hidden and unflagged.
* The game state is IN_PROGRESS.

### SCENARIO 2: Start a new game after game over

**Scenario ID:** GAME-STORY-001-S2

**Architecture References:**
- Chapter 1 — FG-8
- Chapter 6 — Scenario 1
- Chapter 10 — QU-4

**GIVEN**
* The application is running.
* The current game state is WON or LOST.

**WHEN**
* The player selects New Game from the game window.

**THEN**
* A fresh minefield grid with default dimensions
  is displayed.
* All cells are hidden and unflagged.
* The game state is IN_PROGRESS.
* The new board accepts player actions.
* The application process is not restarted.

**Verification:** Execute this scenario separately
for WON and LOST.

---

## GAME-FE-001.1: Initial board rendering

**Story ID:** GAME-FE-001.1
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 1

AS A player
I WANT to see the initial minefield grid
SO THAT I can start playing the game.

### SCENARIO 1: Render the initial board

**Scenario ID:** GAME-FE-001.1-S1

**Architecture References:**
- Chapter 5 — User Interface
- Chapter 6 — Scenario 1

**GIVEN**
* Game Logic has returned an initial game state.
* The board has the default grid dimensions.

**WHEN**
* The User Interface renders the board.

**THEN**
* The displayed number of rows and columns matches
  the board dimensions.
* Every cell is displayed as hidden.
* No mine positions, adjacent mine counts or flags
  are visible.

---

## GAME-FE-001.2: New Game interaction

**Story ID:** GAME-FE-001.2
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 1
- docs/architecture/10-quality-requirements.md — QU-4
- docs/architecture/diagrams/seq-new-game.puml

AS A player
I WANT to start a new game directly from the game window
SO THAT I can play again without restarting the application.

### SCENARIO 1: Request and display a new game

**Scenario ID:** GAME-FE-001.2-S1

**Architecture References:**
- Chapter 5 — User Interface
- Chapter 6 — Scenario 1
- Chapter 10 — QU-4

**GIVEN**
* The application window is open.
* The current game state is WON or LOST.

**WHEN**
* The player clicks the New Game button.

**THEN**
* The User Interface sends a new-game request to
  Game Logic using the default game parameters.
* The User Interface renders the new board after
  receiving the updated game state.
* All displayed cells are hidden and unflagged.
* No previous win or loss indication remains visible.
* The application window remains open.

**Verification:** Execute this scenario separately
for WON and LOST.

---

## GAME-BE-001.1: Game initialisation

**Story ID:** GAME-BE-001.1
**Parent Story:** GAME-STORY-001
**Dependency:** BOARD-STORY-001

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 1
- docs/architecture/08-cross-cutting-concepts.md — Configuration, Testing
- docs/architecture/10-quality-requirements.md — QT-1
- docs/architecture/diagrams/seq-new-game.puml

AS A developer
I WANT Game Logic to initialise a new game using
Board Management
SO THAT the application receives a valid initial
game state.

### SCENARIO 1: Initialise a new game

**Scenario ID:** GAME-BE-001.1-S1

**Architecture References:**
- Chapter 5 — Game Logic, Board Management
- Chapter 6 — Scenario 1
- Chapter 8 — Configuration
- diagrams/seq-new-game.puml

**GIVEN**
* Valid default grid dimensions and mine count
  are defined.

**WHEN**
* Game Logic receives a new-game request.

**THEN**
* Game Logic delegates board creation to Board Management.
* The board contains the requested number of rows
  and columns.
* The board contains exactly the requested number
  of mines.
* The returned board contains calculated adjacent
  mine counts for every safe cell.
* All cells are hidden and unflagged.
* The game state is IN_PROGRESS.
* Game Logic returns the initial game state.

### SCENARIO 2: Initialise a game without a GUI

**Scenario ID:** GAME-BE-001.1-S2

**Architecture References:**
- Chapter 5 — Game Logic, Board Management
- Chapter 8 — Testing
- Chapter 10 — QT-1

**GIVEN**
* Game Logic and Board Management are available.
* No graphical display or Tkinter window is available.

**WHEN**
* A unit test requests a new game.

**THEN**
* The returned board has the requested dimensions
  and mine count.
* All cells are hidden and unflagged.
* The game state is IN_PROGRESS.
* No Tkinter window is created.
* Neither logic component imports Tkinter.

**Implementation Note:**
The mine placement and adjacent mine count algorithms
belong to BOARD-STORY-001. This sub-story covers
their integration into game initialisation and does
not introduce duplicate algorithm implementations.

---

## GAME-BE-001.2: Game state reset

**Story ID:** GAME-BE-001.2
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-8
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 1
- docs/architecture/10-quality-requirements.md — QU-4

AS A developer
I WANT Game Logic to replace the previous game state
when a new game is requested
SO THAT no state from the previous game affects
the new game.

### SCENARIO 1: Reset a completed game

**Scenario ID:** GAME-BE-001.2-S1

**Architecture References:**
- Chapter 1 — FG-8
- Chapter 5 — Game Logic
- Chapter 6 — Scenario 1

**GIVEN**
* The current game state is WON or LOST.

**WHEN**
* Game Logic receives a new-game request.

**THEN**
* A newly initialised board replaces the previous board.
* All cells on the new board are hidden and unflagged.
* The game state changes to IN_PROGRESS.
* No revealed or flagged cell state is carried over
  from the previous game.
* Game Logic returns the new game state.

**Verification:** Execute this scenario separately
for WON and LOST.

---

## GAME-INFRA-001.1: Local application execution and Docker test environment

**Story ID:** GAME-INFRA-001.1
**Parent Story:** GAME-STORY-001
**Dependencies:** BOARD-INFRA-001.1 (for Docker-based automated test execution only)

**Architecture References:**
- docs/architecture/07-deployment-view.md — Deployment Environment
- docs/architecture/07-deployment-view.md — Runtime Structure
- docs/architecture/07-deployment-view.md — Starting the Application
- docs/architecture/08-cross-cutting-concepts.md — Testing

AS A developer
I WANT the application to run in a local Python environment with Tkinter support, and the automated tests to run inside Docker
SO THAT the player can start the game without external infrastructure, and Game Logic tests can be verified reproducibly on any machine.

### SCENARIO 1: Launch the application natively on the local desktop

**Scenario ID:** GAME-INFRA-001.1-S1

**Architecture References:**
- Chapter 7 — Deployment Environment
- Chapter 7 — Runtime Structure
- Chapter 7 — Starting the Application

**GIVEN**
* Python with Tkinter support is installed.
* The application files are available locally.
* No network connection is available.

**WHEN**
* The player runs the application entry point.

**THEN**
* The application starts successfully.
* A Tkinter game window opens.
* The application runs in a single Python process.
* No server, database or cloud service is required.

### SCENARIO 2: Game initialisation tests run headlessly inside Docker

**Scenario ID:** GAME-INFRA-001.1-S2

**Architecture References:**
- Chapter 7 — Deployment Environment
- Chapter 8 — Testing
- docs/architecture/10-quality-requirements.md — QT-1

**GIVEN**
* The `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1.
* No display environment is available inside the container.

**WHEN**
* The developer runs `docker run --rm kata-tests`

**THEN**
* pytest discovers and executes the Game Logic initialisation tests under `tests/`.
* All game initialisation tests execute and pass.
* No Tkinter window is opened and no display-related error is raised.
* The container exits with return code 0.

**Deployment note:** S1 checks native Python/Tkinter startup. The containerized desktop application uses the shared deployment defined in BOARD-INFRA-001.4. S2 uses the separate headless Docker test and CI path defined in BOARD-INFRA-001.1.

---

## GAME-INFRA-001.2: In-memory game state

**Story ID:** GAME-INFRA-001.2
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/07-deployment-view.md — Runtime Structure
- docs/architecture/07-deployment-view.md — Why No External Infrastructure Is Required
- docs/architecture/08-cross-cutting-concepts.md — Configuration

AS A developer
I WANT the game state and configuration to be
stored in memory
SO THAT the application can manage game sessions
without persistent storage.

### SCENARIO 1: Store game state in memory

**Scenario ID:** GAME-INFRA-001.2-S1

**Architecture References:**
- Chapter 7 — Why No External Infrastructure Is Required
- Chapter 8 — Configuration

**GIVEN**
* The application is running.
* No database or external configuration file exists.

**WHEN**
* A new game is initialised.

**THEN**
* The board and game state are available in memory.
* Grid dimensions and mine count are available in memory.
* No database connection is opened.
* No game-state or configuration file is created.

### SCENARIO 2: Discard state when the application closes

**Scenario ID:** GAME-INFRA-001.2-S2

**Architecture References:**
- Chapter 7 — Runtime Structure
- Chapter 7 — Why No External Infrastructure Is Required

**GIVEN**
* A game session exists in memory.

**WHEN**
* The player closes and subsequently relaunches
  the application.

**THEN**
* The previous game session is not restored.
* A fresh game state is initialised.
* All cells are hidden and unflagged.

---

## GAME-INFRA-001.3: Local event handling

**Story ID:** GAME-INFRA-001.3
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/06-runtime-view.md — Scenario 1
- docs/architecture/06-runtime-view.md — Notes on the Runtime Model
- docs/architecture/07-deployment-view.md — Runtime Structure

AS A developer
I WANT new-game events to be handled through
the local Tkinter event loop
SO THAT player actions are processed without
external messaging infrastructure.

### SCENARIO 1: Process a new-game event

**Scenario ID:** GAME-INFRA-001.3-S1

**Architecture References:**
- Chapter 6 — Scenario 1
- Chapter 6 — Notes on the Runtime Model
- Chapter 7 — Runtime Structure

**GIVEN**
* The Tkinter event loop is running.
* The current game state is WON or LOST.

**WHEN**
* A New Game button-click event occurs.

**THEN**
* The event is processed within the local Python process.
* The new-game request is handled synchronously.
* Game Logic returns the updated game state before
  the User Interface re-renders the board.
* No application background worker thread is started
  to process the new-game request.
* No external messaging service is required.

**Verification:** Execute this scenario separately
for WON and LOST.

---

## GAME-INFRA-001.4: Development diagnostics

**Story ID:** GAME-INFRA-001.4
**Parent Story:** GAME-STORY-001

**Architecture References:**
- docs/architecture/08-cross-cutting-concepts.md — Logging
- docs/architecture/08-cross-cutting-concepts.md — Error Handling

AS A developer
I WANT local diagnostic information about game
initialisation
SO THAT I can identify and investigate problems
during development.

### SCENARIO 1: Report successful game initialisation

**Scenario ID:** GAME-INFRA-001.4-S1

**Architecture References:**
- Chapter 8 — Logging

**GIVEN**
* Local development diagnostics are enabled.

**WHEN**
* A new game is successfully initialised.

**THEN**
* A diagnostic message reports successful initialisation.
* The message includes the grid dimensions and mine count.
* The message is available in the local console.
* No external monitoring service or log file is required.

### SCENARIO 2: Report an unexpected initialisation error

**Scenario ID:** GAME-INFRA-001.4-S2

**Architecture References:**
- Chapter 8 — Error Handling

**GIVEN**
* An internal programming error is introduced
  during application startup for verification.

**WHEN**
* The application attempts to initialise the first game.

**THEN**
* A traceback is available in the local console.
* The unexpected exception is not silently suppressed.
* No external error-reporting service is required.

**Implementation Note:**
Use Python's built-in logging module for simple
local development diagnostics.

---

## Verification Approach

- Original story scenarios: manual end-to-end verification.
- FE scenarios: manual GUI verification.
- BE scenarios: automated pytest tests without a GUI.
- Native desktop (manual): check native startup (`GAME-INFRA-001.1-S1`) and in-memory state on the local desktop.
- Containerized desktop (manual): use `BOARD-INFRA-001.4` to launch the application, then reuse `GAME-INFRA-001.2-S2` to check for a fresh session after closing and relaunching it, and `GAME-INFRA-001.3-S1` to check New Game from both WON and LOST.
- Headless Docker (automated): run `docker run --rm kata-tests` for `GAME-INFRA-001.1-S2`, using the shared Docker test and GitHub Actions CI path in `BOARD-INFRA-001.1`.

Scenarios involving WON or LOST must be verified
for both initial states.

## Project-specific Decisions

- Use fixed default grid dimensions and mine count.
- Exact default values will be selected during implementation.
- Do not introduce additional configuration screens.
- Do not require the randomly generated mine layout
  to differ from the previous layout.
- Do not introduce servers, databases,
  cloud services or external messaging infrastructure.
- Reuse the shared application container deployment in `BOARD-INFRA-001.4`.
- Keep all game state in memory.
- Use simple local development diagnostics.

## Bundle Summary

Original stories: 1
FE sub-stories: 2
BE sub-stories: 2
INFRA sub-stories: 4
Total scenarios: 14

The approved project inventory remains:
- Total original stories: 10
- Core stories: 3
- Supporting stories: 7
- Actual Pareto percentage: 30%

---

# GAME-STORY-002: Cell reveal, cascade, win and loss detection

**Story ID:** GAME-STORY-002
**Domain:** GAME
**Priority:** Core
**Dependencies:** BOARD-STORY-001, GAME-STORY-001

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-2, FG-3, FG-5, FG-6, FG-7
- docs/architecture/05-building-block-view.md — Game Logic, Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Scenario 3: Revealing a Mine — Game Over, Notes on the Runtime Model
- docs/architecture/08-cross-cutting-concepts.md — Input Validation, Error Handling, Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-3, QU-2, QU-3, QR-1, QR-3, QR-4
- docs/architecture/12-glossary.md — Cascade Reveal, Cell, Flood-fill, Game State, Mine, Reveal, Safe Cell, Win Condition

## Original Story

AS A player
I WANT to reveal cells on the board, with the game cascading through empty areas automatically, and to receive a clear win or loss outcome
SO THAT I can play a complete game of Minesweeper from first move to final result.

### SCENARIO 1: Revealing a safe cell with a non-zero adjacent mine count

**Scenario ID:** GAME-STORY-002-S1

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-2, FG-5
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QU-2
- docs/architecture/12-glossary.md — Reveal, Safe Cell, Adjacent Mine Count

**GIVEN**
* A 3×3 board has a mine at (1,1). All other cells are safe.
* The safe cell at (0,0) has an adjacent mine count of 1.
* The game state is IN_PROGRESS.
* The cell at (0,0) is hidden.

**WHEN**
* The player reveals cell (0,0).

**THEN**
* The cell at (0,0) is revealed and indicates an adjacent mine count of 1.
* No other hidden cells are revealed.
* The game state remains IN_PROGRESS.

### SCENARIO 2: Cascade reveal from a zero-count safe cell reveals all reachable safe cells

**Scenario ID:** GAME-STORY-002-S2

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-3
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QR-1
- docs/architecture/12-glossary.md — Cascade Reveal, Flood-fill, Safe Cell

**GIVEN**
* A 3×3 board has a mine at (0,0). All other cells are safe.
* The safe cell counts are: (0,1)=1, (0,2)=0, (1,0)=1, (1,1)=1, (1,2)=0, (2,0)=0, (2,1)=0, (2,2)=0.
* The game state is IN_PROGRESS.
* All cells are hidden and unflagged.

**WHEN**
* The player reveals cell (2,2), which has an adjacent mine count of 0.

**THEN**
* All 8 safe cells are revealed in a single update.
* The mine cell at (0,0) is not revealed.
* Each revealed safe cell indicates its correct adjacent mine count.
* The game state transitions to WON, as all safe cells are now revealed.

### SCENARIO 3: Cascade terminates at non-zero-count boundary cells

**Scenario ID:** GAME-STORY-002-S3

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-3
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/12-glossary.md — Cascade Reveal, Flood-fill

**GIVEN**
* A 4×4 board has mines at (0,0) and (0,3).
* The safe cell counts are: (0,1)=1, (0,2)=1; all four row-1 cells have a count of 1; all eight cells in rows 2 and 3 have a count of 0.
* The game state is IN_PROGRESS.
* All cells are hidden and unflagged.

**WHEN**
* The player reveals cell (3,0), which has an adjacent mine count of 0.

**THEN**
* The cascade reveals 12 safe cells: all four cells in row 1 and all eight cells in rows 2 and 3.
* The row-1 cells are revealed as boundary cells — they are reached by the cascade but, having a non-zero adjacent count, do not cause further expansion.
* The safe cells (0,1) and (0,2) remain hidden, as they lie beyond the cascade boundary.
* The mine cells at (0,0) and (0,3) are not revealed.
* The game state remains IN_PROGRESS, as (0,1) and (0,2) have not yet been revealed.

### SCENARIO 4: Revealing a mine ends the game with LOST and exposes all mines

**Scenario ID:** GAME-STORY-002-S4

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-6
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 3: Revealing a Mine — Game Over
- docs/architecture/10-quality-requirements.md — QU-3, QR-1
- docs/architecture/12-glossary.md — Mine, Game State

**GIVEN**
* A 3×3 board has mines at (1,1) and (2,2). All other cells are safe.
* The game state is IN_PROGRESS.
* The cell at (1,1) is hidden.

**WHEN**
* The player reveals cell (1,1).

**THEN**
* The game state transitions to LOST.
* Both mine positions, (1,1) and (2,2), are exposed.
* No safe cells are revealed as a consequence of the loss.
* No further reveal actions are accepted.

### SCENARIO 5: Revealing all safe cells wins the game without requiring mines to be flagged

**Scenario ID:** GAME-STORY-002-S5

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-7
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/10-quality-requirements.md — QR-4
- docs/architecture/12-glossary.md — Win Condition, Safe Cell

**GIVEN**
* A 3×3 board has a mine at (1,1). All 8 safe cells have an adjacent mine count of 1.
* Seven safe cells — (0,0), (0,1), (0,2), (1,0), (1,2), (2,0) and (2,1) — have been revealed individually through separate reveal actions.
* The cell at (2,2) is the only remaining hidden safe cell.
* The mine at (1,1) is not flagged.
* The game state is IN_PROGRESS.

**WHEN**
* The player reveals cell (2,2).

**THEN**
* The cell at (2,2) is revealed and indicates an adjacent mine count of 1.
* The game state transitions to WON.
* The win condition is satisfied without any mine being flagged.

### SCENARIO 6: A complete desktop game remains responsive and displays the correct state

**Scenario ID:** GAME-STORY-002-S6

**Architecture References:**
- docs/architecture/06-runtime-view.md — Scenario 1: Starting a New Game; Scenario 2: Revealing a Safe Cell; Scenario 3: Revealing a Mine — Game Over; Notes on the Runtime Model
- docs/architecture/10-quality-requirements.md — QR-1, QR-4

**GIVEN**
* The desktop application is not running. For each independent run, use a known mine layout matching the approved default dimensions and mine count, with expected displayed cell states at startup and after each planned move.
* One sequence ends by revealing the last safe cell; the other ends by revealing a mine.

**WHEN**
* The player launches the desktop application and plays the planned sequence through to its outcome. Repeat from a fresh application launch for the other outcome.

**THEN**
* Neither session crashes or freezes from startup through the final display, and every move receives its expected visible response.
* In each session the displayed cell states match the expected states at startup and after every move, including the final board.
* The winning run displays a win message. The losing run displays a game-over message and all mine positions.

---

## GAME-FE-002.1: Rendering a revealed cell with its adjacent mine count

**Story ID:** GAME-FE-002.1
**Parent Story:** GAME-STORY-002

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-2, FG-5
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Notes on the Runtime Model
- docs/architecture/10-quality-requirements.md — QU-2

AS A player
I WANT a revealed safe cell to indicate its adjacent mine count
SO THAT I can deduce where mines are located.

### SCENARIO 1: Revealed cell indicates its adjacent mine count

**Scenario ID:** GAME-FE-002.1-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QU-2

**GIVEN**
* Game Logic has returned an updated game state in which cell (0,0) is revealed with an adjacent mine count of 1.

**WHEN**
* The User Interface renders the updated board state.

**THEN**
* Cell (0,0) is displayed as revealed.
* The adjacent mine count of 1 is visibly indicated on that cell.
* All other previously hidden cells remain displayed as hidden.

**Note:** The exact visual representation of the adjacent mine count — a digit, a colour, or another indicator — is an implementation decision for the UI layer, addressed in UI-STORY-002.

### SCENARIO 2: Cascade reveal updates all affected cells in a single render

**Scenario ID:** GAME-FE-002.1-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Notes on the Runtime Model

**GIVEN**
* Game Logic has returned an updated game state containing multiple newly revealed cells from a cascade.

**WHEN**
* The User Interface renders the updated board state.

**THEN**
* All newly revealed cells are displayed simultaneously in a single update.
* Each revealed cell visibly indicates its adjacent mine count, including cells with a count of zero.
* The User Interface renders the final state returned by Game Logic, not a series of incremental intermediate states.

**Note:** The visual representation of a zero-count cell — blank, a zero digit, or another indicator — is an implementation decision for the UI layer, addressed in UI-STORY-002.

---

## GAME-FE-002.2: Displaying the game-over state

**Story ID:** GAME-FE-002.2
**Parent Story:** GAME-STORY-002

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-6
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 3: Revealing a Mine — Game Over
- docs/architecture/10-quality-requirements.md — QU-3

AS A player
I WANT to see all mine positions and a game-over message when I reveal a mine
SO THAT I understand the outcome and can choose to start a new game.

### SCENARIO 1: Game-over state renders all mine positions and a loss message

**Scenario ID:** GAME-FE-002.2-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/06-runtime-view.md — Scenario 3: Revealing a Mine — Game Over
- docs/architecture/10-quality-requirements.md — QU-3

**GIVEN**
* The game is in progress and an unrevealed, unflagged mine is displayed as hidden.

**WHEN**
* The player left-clicks that cell, and Game Logic returns LOST with all mine positions exposed.

**THEN**
* The first UI update after that click shows both all mine positions and the game-over message in the same window, without further player input.
* The board no longer accepts reveal or flag interactions.

---

## GAME-FE-002.3: Displaying the win state

**Story ID:** GAME-FE-002.3
**Parent Story:** GAME-STORY-002

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-7
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/10-quality-requirements.md — QR-4

AS A player
I WANT to see a win message when I reveal all safe cells
SO THAT I know I have won the game.

### SCENARIO 1: Win state renders a win message

**Scenario ID:** GAME-FE-002.3-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — User Interface
- docs/architecture/10-quality-requirements.md — QR-4

**GIVEN**
* Game Logic has returned a game state of WON.

**WHEN**
* The User Interface renders the updated game state.

**THEN**
* A win message is displayed in the game window.
* The board no longer accepts reveal or flag interactions.

---

## GAME-BE-002.1: Cell reveal and game state update

**Story ID:** GAME-BE-002.1
**Parent Story:** GAME-STORY-002
**Dependencies:** BOARD-STORY-001, GAME-STORY-001

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-2, FG-5
- docs/architecture/05-building-block-view.md — Game Logic, Board Management, Relationships and Dependency Directions
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/08-cross-cutting-concepts.md — Input Validation, Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-3, QU-2, QR-3

AS A developer
I WANT Game Logic to retrieve cell data from Board Management, mark a safe cell as revealed, and return the updated game state
SO THAT the User Interface can display the correct cell state after a reveal action.

### SCENARIO 1: Revealing a safe cell with a non-zero count marks it as revealed

**Scenario ID:** GAME-BE-002.1-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QT-1, QR-3

**GIVEN**
* A 3×3 board has a mine at (1,1). All other cells have an adjacent mine count of 1.
* The game state is IN_PROGRESS.
* The cell at (0,0) is hidden.
* No Tkinter window is open.

**WHEN**
* Game Logic receives a reveal request for cell (0,0).

**THEN**
* The cell at (0,0) is marked as revealed with an adjacent mine count of 1 in the returned game state.
* No other cell states are changed.
* The game state remains IN_PROGRESS.

### SCENARIO 2: Revealing an already-revealed cell does not change game state

**Scenario ID:** GAME-BE-002.1-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/08-cross-cutting-concepts.md — Input Validation

**GIVEN**
* The cell at (0,0) is already revealed.
* The game state is IN_PROGRESS.

**WHEN**
* Game Logic receives a reveal request for cell (0,0).

**THEN**
* The game state is not modified.
* No exception is raised.

**Architecture note:** The architecture assigns primary filtering of already-revealed cells to the User Interface (docs/architecture/08-cross-cutting-concepts.md — Input Validation). Game Logic applies a second check as a consistent safeguard.

### SCENARIO 3: Flagged cell is not revealed

**Scenario ID:** GAME-BE-002.1-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 4: Flagging or Unflagging a Cell
- docs/architecture/08-cross-cutting-concepts.md — Input Validation
- docs/architecture/12-glossary.md — Flag

**GIVEN**
* The cell at (1,0) is flagged and unrevealed.
* The game state is IN_PROGRESS.

**WHEN**
* Game Logic receives a reveal request for cell (1,0).

**THEN**
* The cell at (1,0) remains flagged and unrevealed.
* The game state is not modified.
* No exception is raised.

---

## GAME-BE-002.2: Cascade reveal

**Story ID:** GAME-BE-002.2
**Parent Story:** GAME-STORY-002
**Dependencies:** GAME-BE-002.1

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-3
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Notes on the Runtime Model
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-3
- docs/architecture/12-glossary.md — Cascade Reveal, Flood-fill

AS A developer
I WANT Game Logic to perform a flood-fill cascade when a revealed cell has an adjacent mine count of zero, iterating through unrevealed unflagged neighbours
SO THAT the player sees the full safe area revealed in a single update.

### SCENARIO 1: Cascade from a zero-count cell reveals all reachable safe cells

**Scenario ID:** GAME-BE-002.2-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QT-3

**GIVEN**
* A 3×3 board has a mine at (0,0).
* Safe cell counts: (0,1)=1, (0,2)=0, (1,0)=1, (1,1)=1, (1,2)=0, (2,0)=0, (2,1)=0, (2,2)=0.
* The game state is IN_PROGRESS.
* All cells are hidden and unflagged.
* No Tkinter window is open.

**WHEN**
* Game Logic receives a reveal request for cell (2,2).

**THEN**
* All 8 safe cells are marked as revealed in the returned game state.
* The mine cell at (0,0) is not revealed.
* The complete set of revealed cells is returned in a single state update.

### SCENARIO 2: Cascade does not cross into flagged cells

**Scenario ID:** GAME-BE-002.2-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/12-glossary.md — Cascade Reveal, Flag, Safe Cell

**GIVEN**
* A 3×3 board has a mine at (0,0).
* Safe cell counts: (0,1)=1, (0,2)=0, (1,0)=1, (1,1)=1, (1,2)=0, (2,0)=0, (2,1)=0, (2,2)=0.
* The safe cell at (0,2) is flagged. All other non-mine cells are hidden.
* The game state is IN_PROGRESS.

**WHEN**
* Game Logic receives a reveal request for cell (2,2).

**THEN**
* The 7 non-flagged safe cells — (0,1), (1,0), (1,1), (1,2), (2,0), (2,1) and (2,2) — are revealed.
* The flagged cell at (0,2) is not revealed and remains flagged.
* The mine cell at (0,0) is not revealed.
* The game state remains IN_PROGRESS, because the flagged safe cell at (0,2) has not been revealed and the win condition is not yet satisfied.

### SCENARIO 3: Cascade terminates at non-zero-count boundary cells

**Scenario ID:** GAME-BE-002.2-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/12-glossary.md — Cascade Reveal, Flood-fill

**GIVEN**
* A 4×4 board has mines at (0,0) and (0,3).
* All eight cells in rows 2 and 3 have an adjacent count of 0. All four row-1 cells have an adjacent count of 1. (0,1) and (0,2) have an adjacent count of 1.
* All cells are hidden and unflagged.
* The game state is IN_PROGRESS.

**WHEN**
* Game Logic receives a reveal request for cell (3,0).

**THEN**
* The 12 safe cells comprising all of rows 1, 2 and 3 are revealed.
* The row-1 cells are revealed as cascade boundary cells — they are reached and revealed but, having a non-zero adjacent count, do not cause further expansion.
* The safe cells (0,1) and (0,2) remain hidden, as they lie beyond the cascade boundary.
* The mine cells at (0,0) and (0,3) are not revealed.
* The game state remains IN_PROGRESS.

---

## GAME-BE-002.3: Win and loss detection

**Story ID:** GAME-BE-002.3
**Parent Story:** GAME-STORY-002
**Dependencies:** GAME-BE-002.1, GAME-BE-002.2

**Architecture References:**
- docs/architecture/01-introduction-and-goals.md — FG-6, FG-7
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Scenario 3: Revealing a Mine — Game Over
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1, QR-1, QR-4
- docs/architecture/12-glossary.md — Game State, Mine, Win Condition, Safe Cell

AS A developer
I WANT Game Logic to detect the win condition after each safe cell reveal and the loss condition when a mine is revealed, and to set game state accordingly
SO THAT the application correctly terminates a game session and prevents further moves.

### SCENARIO 1: Revealing a mine sets game state to LOST and exposes all mines

**Scenario ID:** GAME-BE-002.3-S1

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic, Board Management
- docs/architecture/06-runtime-view.md — Scenario 3: Revealing a Mine — Game Over
- docs/architecture/10-quality-requirements.md — QT-1, QR-1

**GIVEN**
* A 3×3 board has mines at (1,1) and (2,2).
* The game state is IN_PROGRESS.
* The cell at (1,1) is hidden.
* No Tkinter window is open.

**WHEN**
* Game Logic receives a reveal request for cell (1,1).

**THEN**
* The game state is set to LOST.
* Both mine positions, (1,1) and (2,2), are exposed in the returned game state.
* No further reveal or flag requests are processed.

**Reliability note:** This scenario verifies the loss state transition and mine exposure, contributing indirectly to QR-1. `GAME-STORY-002-S6` verifies full-session reliability directly on the desktop.

### SCENARIO 2: Revealing the last safe cell sets game state to WON

**Scenario ID:** GAME-BE-002.3-S2

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/10-quality-requirements.md — QR-4
- docs/architecture/12-glossary.md — Win Condition, Safe Cell

**GIVEN**
* A 3×3 board has a mine at (1,1). All 8 safe cells have an adjacent mine count of 1.
* Seven safe cells have already been revealed. The cell at (2,2) is the only remaining hidden safe cell.
* The mine at (1,1) is not flagged.
* The game state is IN_PROGRESS.
* No Tkinter window is open.

**WHEN**
* Game Logic receives a reveal request for cell (2,2).

**THEN**
* The cell at (2,2) is marked as revealed with an adjacent mine count of 1 in the returned game state.
* All 8 safe cells are now revealed.
* The game state is set to WON.
* The win condition is satisfied without any mine having been flagged.

### SCENARIO 3: Win condition is evaluated after every reveal, including cascades

**Scenario ID:** GAME-BE-002.3-S3

**Architecture References:**
- docs/architecture/05-building-block-view.md — Game Logic
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell
- docs/architecture/10-quality-requirements.md — QR-4
- docs/architecture/12-glossary.md — Win Condition, Cascade Reveal

**GIVEN**
* A 3×3 board has a mine at (0,0). All 8 safe cells are hidden and unflagged.
* The game state is IN_PROGRESS.

**WHEN**
* The player reveals cell (2,2), triggering a cascade that reveals all 8 safe cells.

**THEN**
* After the cascade completes, Game Logic evaluates the win condition.
* All safe cells are revealed.
* The game state is set to WON in the same update that returns the cascade results.

---

## GAME-INFRA-002.1: Headless test execution for Game Logic reveal scenarios inside Docker

**Story ID:** GAME-INFRA-002.1
**Parent Story:** GAME-STORY-002
**Dependencies:** BOARD-INFRA-001.1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-4
- docs/architecture/05-building-block-view.md — Game Logic, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-3
- docs/architecture/11-risks-and-technical-debts.md — R-2: Tkinter Desktop Environment Dependency

AS A developer
I WANT to run Game Logic reveal, cascade and outcome tests headlessly inside Docker
SO THAT the core gameplay rules can be verified reproducibly on any machine without a display.

### SCENARIO 1: Game Logic reveal and outcome tests pass inside the Docker container without a graphical display

**Scenario ID:** GAME-INFRA-002.1-S1

**Architecture References:**
- docs/architecture/02-constraints.md — TC-4
- docs/architecture/05-building-block-view.md — Game Logic, Testability and Maintainability
- docs/architecture/08-cross-cutting-concepts.md — Testing
- docs/architecture/10-quality-requirements.md — QT-1, QT-3

**GIVEN**
* The `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1.
* No display environment is available inside the container.

**WHEN**
* The developer runs `docker run --rm kata-tests`

**THEN**
* pytest discovers and executes the Game Logic reveal, cascade and outcome tests under `tests/`.
* All tests execute and pass.
* No Tkinter window is opened and no display-related error is raised.
* The container exits with return code 0.

**Deployment note:** The Docker build-and-test environment and CI pipeline are defined in BOARD-INFRA-001.1. In-memory game state is defined in GAME-INFRA-001.2. This sub-story does not re-specify those. It verifies that the reveal and outcome scenarios in GAME-STORY-002 are exercisable headlessly inside Docker, consistent with TC-4 and QT-3.

---

## GAME-INFRA-002.2: Synchronous in-process reveal event handling

**Story ID:** GAME-INFRA-002.2
**Parent Story:** GAME-STORY-002
**Dependencies:** None

**Architecture References:**
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Scenario 3: Revealing a Mine — Game Over, Notes on the Runtime Model
- docs/architecture/07-deployment-view.md — Runtime Structure
- docs/architecture/10-quality-requirements.md — QU-2

AS A developer
I WANT reveal and cascade events to be processed synchronously within the single Python process
SO THAT Game Logic returns the complete updated game state before the User Interface re-renders, without background threads or external messaging.

### SCENARIO 1: Reveal and cascade are processed synchronously, with no perceptible delay

**Scenario ID:** GAME-INFRA-002.2-S1

**Architecture References:**
- docs/architecture/06-runtime-view.md — Scenario 2: Revealing a Safe Cell, Notes on the Runtime Model
- docs/architecture/07-deployment-view.md — Runtime Structure
- docs/architecture/10-quality-requirements.md — QU-2

**GIVEN**
* The Tkinter event loop is running.
* The game state is IN_PROGRESS.
* A reveal action is received for a cell with an adjacent mine count of 0.

**WHEN**
* The User Interface passes the reveal request to Game Logic.

**THEN**
* The cascade is performed entirely within the same synchronous call.
* Game Logic returns the complete updated state — including all cascade-revealed cells and the evaluated win or loss condition — before the User Interface re-renders.
* No background worker thread is started to process the reveal or cascade.
* No external messaging service is required.
* Manual desktop verification confirms that revealing a safe cell or triggering a cascade produces the expected visible result without perceptible delay, consistent with the QU-2 requirement (docs/architecture/10-quality-requirements.md — QU-2).

---

## Verification Approach

- **Original story scenarios:** manual end-to-end verification using the stated grid fixtures, confirming correct cell states, cascade behaviour and game outcome messages in the running application.
- **QR-1 (`GAME-STORY-002-S6`):** manually run separate win and loss sessions in both the native desktop application and the containerized desktop application (`BOARD-INFRA-001.4`). The integrated UI from `UI-STORY-001` is a verification prerequisite, not an implementation dependency of `GAME-STORY-002`.
- **BE scenarios:** automated pytest unit tests without a GUI. Tests instantiate Board Management with fixed mine layouts, drive Game Logic through reveal sequences, and assert on resulting cell states, cascade coverage and game state transitions (docs/architecture/10-quality-requirements.md — QT-1, QT-3, QR-3, QR-4).
- **FE scenarios:** manual GUI verification. The User Interface renders without automated headless testing (docs/architecture/11-risks-and-technical-debts.md — TD-3: UI Not Covered by Automated Tests).
- **INFRA-002.1:** automated headless Docker/CI — run `docker run --rm kata-tests` after building per `BOARD-INFRA-001.1` and confirm exit code 0 with no Tkinter errors.
- **INFRA-002.2:** inspect the synchronous call model and manually confirm that a single player action completes the visible cascade with no perceptible delay in both the native and containerized desktop applications.

---

## Project-specific Decisions

- The exact representation of the game state returned to the User Interface is an implementation decision to be confirmed during development.
- The specific visual appearance of revealed cells, mine cells and the win/loss message is an implementation decision for the UI layer, addressed in UI-STORY-001 and UI-STORY-002.
- Input filtering of reveal requests for already-revealed cells is primarily the responsibility of the User Interface (docs/architecture/08-cross-cutting-concepts.md — Input Validation). The Game Logic second-check in GAME-BE-002.1-S2 is a defensive safeguard, not a primary responsibility.
- Post-game input rejection is the primary responsibility of GAME-STORY-004. The assertion that no further actions are processed in GAME-BE-002.3-S1 records the state transition; it does not duplicate the full input rejection requirement.
- Reuse native runtime (`GAME-INFRA-001.1`), shared containerized deployment (`BOARD-INFRA-001.4`), in-memory state (`GAME-INFRA-001.2`), and headless Docker/CI (`BOARD-INFRA-001.1`). This story introduces no new deployment, runtime, storage or messaging infrastructure.

---

## Bundle Summary

| Item | Count |
|---|---|
| Original stories | 1 |
| FE sub-stories | 3 |
| BE sub-stories | 3 |
| INFRA sub-stories | 2 |
| Total scenarios | 21 |

Scenario breakdown: 6 original + 2 (GAME-FE-002.1) + 1 (GAME-FE-002.2) + 1 (GAME-FE-002.3) + 3 (GAME-BE-002.1) + 3 (GAME-BE-002.2) + 3 (GAME-BE-002.3) + 1 (GAME-INFRA-002.1) + 1 (GAME-INFRA-002.2) = 21.

---

# GAME-STORY-003: Cell flagging and unflagging

**Story ID:** GAME-STORY-003\
**Domain:** GAME · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `BOARD-STORY-002`, `GAME-STORY-001`

**Architecture References:** `docs/architecture/01-introduction-and-goals.md` — FG-4; `docs/architecture/06-runtime-view.md` — Scenario 4: Flagging or Unflagging a Cell; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/10-quality-requirements.md` — QU-5; `docs/architecture/diagrams/seq-flag-cell.puml`.

## Original story

AS A player\
I WANT to place and remove flags on unrevealed cells\
SO THAT I can mark suspected mines and revise my guesses without accidentally revealing a marked cell.

### SCENARIO 1: Place and remove a flag on the same cell

**Scenario ID:** `GAME-STORY-003-S1`\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Scenario 4; `docs/architecture/10-quality-requirements.md` — QU-5.

**GIVEN** a game is in progress and a cell is hidden and unflagged\
**WHEN** the player right-clicks the cell twice in succession\
**THEN** the first click visibly flags it and the second returns it to the hidden, unflagged appearance. Each change is visible without further input. No other cell changes, and the game remains in progress.

### SCENARIO 2: Right-clicking a revealed cell has no effect

**Scenario ID:** `GAME-STORY-003-S2`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/10-quality-requirements.md` — QR-2, revealed-cell case.

**GIVEN** a game is in progress and a cell is already revealed\
**WHEN** the player right-clicks that cell\
**THEN** it remains revealed and unflagged, the board and game state are unchanged, and no error or feedback is shown.

### SCENARIO 3: Removing a flag lets the player reveal the cell again

**Scenario ID:** `GAME-STORY-003-S3`\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Scenario 2: Revealing a Safe Cell; Scenario 4: Flagging or Unflagging a Cell.

**GIVEN** a game is in progress and a hidden safe cell with a non-zero adjacent mine count is flagged\
**WHEN** the player left-clicks it, right-clicks to remove the flag, then left-clicks it again\
**THEN** the first left-click leaves it flagged and unrevealed; the right-click removes the flag without revealing it; and the final left-click reveals the cell and displays its adjacent mine count.

## GAME-FE-003.1 — Forward flag actions and render the result

**Story ID:** GAME-FE-003.1\
**Parent Story:** `GAME-STORY-003`\
**Dependencies:** `GAME-BE-003.1`\
**Architecture References:** `docs/architecture/05-building-block-view.md` — User Interface; Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenario 4; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation.

AS A player\
I WANT right-clicks to update the flag on an unrevealed cell and do nothing on a revealed cell\
SO THAT the board responds predictably as I mark suspected mines.

### SCENARIO 1: Render the flag state returned by Game Logic

**Scenario ID:** `GAME-FE-003.1-S1`\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Scenario 4; Notes on the Runtime Model; `docs/architecture/10-quality-requirements.md` — QU-5.

**GIVEN** the UI displays an unrevealed cell during an active game; verify separately for flagged and unflagged cells\
**WHEN** the player right-clicks the cell\
**THEN** the UI sends one toggle action for that cell to Game Logic and renders the returned flag state on that cell without further input. It does not access Board Management directly.

### SCENARIO 2: Filter a right-click on a revealed cell

**Scenario ID:** `GAME-FE-003.1-S2`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation.

**GIVEN** the UI displays a revealed cell during an active game\
**WHEN** the player right-clicks it\
**THEN** the UI sends no toggle action to Game Logic and leaves the display unchanged without showing an error.

## GAME-BE-003.1 — Apply flag eligibility and toggling rules

**Story ID:** GAME-BE-003.1\
**Parent Story:** `GAME-STORY-003`\
**Dependencies:** `BOARD-BE-002.1`; `GAME-STORY-001`\
**Architecture References:** `docs/architecture/05-building-block-view.md` — Game Logic; Relationships and Dependency Directions; `docs/architecture/06-runtime-view.md` — Scenario 4; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/diagrams/seq-flag-cell.puml`.

AS A developer\
I WANT Game Logic to decide whether a flag action is allowed and delegate eligible cell updates to Board Management\
SO THAT the same rules apply regardless of how the UI sends the action.

### SCENARIO 1: Toggle only the addressed unrevealed cell

**Scenario ID:** `GAME-BE-003.1-S1`\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Scenario 4; `docs/architecture/diagrams/seq-flag-cell.puml`.

**GIVEN** a game is in progress and the addressed cell is unrevealed; verify separately for flagged and unflagged cells\
**WHEN** Game Logic receives a toggle action for that valid coordinate\
**THEN** Game Logic sets or clears the flag through Board Management and returns the resulting state. Only the addressed cell’s flag state changes; no cell is revealed and the game remains in progress.

### SCENARIO 2: Reject a toggle on a revealed cell even if it reaches Game Logic

**Scenario ID:** `GAME-BE-003.1-S2`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/06-runtime-view.md` — Scenario 4.

**GIVEN** a game is in progress and the addressed cell is already revealed\
**WHEN** Game Logic receives a toggle action directly for that cell\
**THEN** it makes no Board mutation, leaves the board and game state unchanged, and raises no exception.

**Reuse:** `BOARD-BE-002.1-S2/S3` already verify storing and clearing flags. `GAME-BE-002.1-S3` verifies direct reveal rejection, and `GAME-BE-002.2-S2` verifies that cascades skip flagged cells. This bundle adds the flag-to-unflag player flow, not another reveal guard. Post-game input remains in `GAME-STORY-004`.

## GAME-INFRA-003.1 — Verify flag toggling headlessly inside Docker

**Story ID:** GAME-INFRA-003.1\
**Parent Story:** `GAME-STORY-003`\
**Dependencies:** `GAME-BE-003.1`; reuses `BOARD-INFRA-001.1` for the Docker build-and-test environment and `GAME-INFRA-001.2` for in-memory state.\
**Architecture References:** `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model; `docs/architecture/07-deployment-view.md` — Runtime Structure; Why No External Infrastructure Is Required; `docs/architecture/08-cross-cutting-concepts.md` — Testing; Logging; `docs/architecture/10-quality-requirements.md` — QT-1.

AS A developer\
I WANT flag-rule tests to run headlessly inside Docker against in-memory state\
SO THAT I can verify flag behavior in the same reproducible environment used for all automated tests.

### SCENARIO 1: Flag-rule tests pass inside the Docker container without a display

**Scenario ID:** `GAME-INFRA-003.1-S1`\
**Architecture References:** `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/10-quality-requirements.md` — QT-1.

**GIVEN** the `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1 and no display is available inside the container\
**WHEN** the developer runs `docker run --rm kata-tests`\
**THEN** all Game Logic flag-rule test cases pass in the Docker environment without opening a Tkinter window or requiring persistent storage.

**Infrastructure scope:** The existing synchronous UI → Game Logic → Board Management call path handles the right-click and returns state before rendering (`GAME-FE-003.1-S1`). Docker build, CI, in-memory state, event handling and diagnostics are covered by BOARD-INFRA-001.1, GAME-INFRA-001.2, GAME-INFRA-001.3 and GAME-INFRA-001.4. No new deployment, storage, messaging, or diagnostics are required. An ignored right-click is normal input, not an error to report.

## Verification approach

- **Headless Docker/CI:** Use pytest for BE and `GAME-INFRA-003.1-S1` via `BOARD-INFRA-001.1`.
- **Manual desktop:** Check the three Original scenarios in both the native application and the containerized application launched via `BOARD-INFRA-001.4`. Inspect or trace FE call boundaries to confirm one Game Logic call for an unrevealed cell and none for a revealed cell.

This directly covers **FG-4**, **QU-5**, the revealed-cell right-click case of **QR-2**, and headless execution of these tests under **QT-1**.

---

# GAME-STORY-004: Post-game input rejection

**Story ID:** GAME-STORY-004\
**Domain:** GAME · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `GAME-STORY-002`

**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling; `docs/architecture/06-runtime-view.md` — Scenario 3: Revealing a Mine — Game Over; `docs/architecture/10-quality-requirements.md` — QR-2.

## Original story

AS A player\
I WANT board clicks to have no effect after I win or lose\
SO THAT the final board and result remain visible and unchanged until I choose to start a new game.

### SCENARIO 1: Board clicks leave the finished game unchanged

**Scenario ID:** `GAME-STORY-004-S1`\
**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/06-runtime-view.md` — Scenario 3: Revealing a Mine — Game Over; `docs/architecture/10-quality-requirements.md` — QR-2, QR-4.

**GIVEN** the application displays a finished game with the following targets:

| Outcome | Revealed target | Unrevealed, unflagged target | Flagged target |
|---|---|---|---|
| `WON` | A revealed safe cell; all safe cells are revealed | An unrevealed, unflagged mine | An unrevealed, flagged mine |
| `LOST` | A safe cell revealed before the loss | An unrevealed, unflagged safe cell | An unrevealed, flagged safe cell |

**WHEN** the player left-clicks and right-clicks each target in separate cases for both outcomes\
**THEN** no cell is revealed, flagged, or unflagged. The final board, mine visibility, and displayed outcome remain unchanged, with no error or warning.

## GAME-FE-004.1 — Ignore board events after game over

**Story ID:** GAME-FE-004.1\
**Parent Story:** `GAME-STORY-004`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — User Interface; Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation.

AS A player\
I WANT the finished board to ignore clicks silently\
SO THAT I can inspect the result without changing it.

### SCENARIO 1: Do not forward clicks from a finished board

**Scenario ID:** `GAME-FE-004.1-S1`\
**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model.

**GIVEN** the UI displays the state returned by Game Logic for each `WON` and `LOST` setup in `GAME-STORY-004-S1`\
**WHEN** a left- or right-click occurs on each target in that outcome’s row, tested independently\
**THEN** the UI sends no reveal or flag-toggle action to Game Logic, shows no input-related message, and keeps displaying the final state.

## GAME-BE-004.1 — Reject post-game actions that reach Game Logic

**Story ID:** GAME-BE-004.1\
**Parent Story:** `GAME-STORY-004`\
**Dependencies:** `GAME-STORY-002`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Game Logic; Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling.

AS A developer\
I WANT Game Logic to reject reveal and flag-toggle actions after a win or loss\
SO THAT the finished game is protected even if an action bypasses the UI filter.

### SCENARIO 1: Discard post-game actions before delegating to Board Management

**Scenario ID:** `GAME-BE-004.1-S1`\
**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Input Validation; Error Handling.

**GIVEN** Game Logic holds a completed game in each `WON` and `LOST` setup in `GAME-STORY-004-S1`\
**WHEN** it receives reveal and flag-toggle actions directly, testing each action independently at the valid coordinates for each target in that outcome’s row\
**THEN** it discards the action without delegating it to Board Management or raising an exception. The board and game state are unchanged.

## GAME-INFRA-004.1 — Verify post-game rejection headlessly inside Docker

**Story ID:** GAME-INFRA-004.1\
**Parent Story:** `GAME-STORY-004`\
**Dependencies:** `GAME-BE-004.1`; reuses `BOARD-INFRA-001.1` for the Docker build-and-test environment and `GAME-INFRA-001.2` for in-memory state.\
**Architecture references:** `docs/architecture/06-runtime-view.md` — Notes on the Runtime Model; `docs/architecture/07-deployment-view.md` — Runtime Structure; Why No External Infrastructure Is Required; `docs/architecture/08-cross-cutting-concepts.md` — Testing; Error Handling; Logging; `docs/architecture/10-quality-requirements.md` — QT-1.

AS A developer\
I WANT to verify rejection of post-game actions headlessly inside Docker\
SO THAT both terminal states can be tested in the reproducible automated suite.

### SCENARIO 1: Terminal-state rejection tests run headlessly inside the Docker container

**Scenario ID:** `GAME-INFRA-004.1-S1`\
**Architecture references:** `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/10-quality-requirements.md` — QT-1.

**GIVEN** the `kata-tests` Docker image has been built per BOARD-INFRA-001.1-S1 and no display is available inside the container\
**WHEN** the developer runs `docker run --rm kata-tests`\
**THEN** the post-game Game Logic test cases for both terminal states execute and pass without opening a Tkinter window or requiring persistent storage.

**Infrastructure scope:** Docker build, CI, in-memory state, event handling and diagnostics are covered by BOARD-INFRA-001.1, GAME-INFRA-001.2, GAME-INFRA-001.3 and GAME-INFRA-001.4. Board clicks use the existing local event loop and synchronous call path. The FE scenario verifies they stop at the UI after game over. No new deployment, storage, messaging, or diagnostics are needed; ignored clicks are not errors.

## Verification and coverage

- **Manual desktop:** Verify the original scenario in both the native application and the containerized application launched via `BOARD-INFRA-001.4`. Inspect or trace the FE boundary to confirm that no board action is forwarded.
- **Headless Docker/CI:** Use pytest for BE and `GAME-INFRA-004.1-S1` via `BOARD-INFRA-001.1`.
- Reuse the approved win/loss and restart scenarios to establish terminal states and verify that New Game still works. The active-game revealed-cell cases remain covered by `GAME-BE-002.1-S2` and `GAME-STORY-003-S2`; they are not repeated here.
- Directly covers the **post-game branch of QR-2** and headless execution for these tests under **QT-1**. It supports **QR-1** indirectly; it does not verify full-session reliability.

---

# GAME-STORY-005: Component boundary protection

**Story ID:** GAME-STORY-005\
**Domain:** GAME · **Priority:** Supporting · **Status:** Approved\
**Dependencies:** `BOARD-STORY-001`, `GAME-STORY-001`\
**Architecture references:** `docs/architecture/02-constraints.md` — TC-4, SC-3; `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; Testability and Maintainability; `docs/architecture/08-cross-cutting-concepts.md` — Separation of Concerns; `docs/architecture/10-quality-requirements.md` — QT-4, QM-1–QM-4; `docs/architecture/11-risks-and-technical-debts.md` — R-1.

## Original story

AS A developer\
I WANT to change and test a game rule without changing Board Management or the UI\
SO THAT gameplay changes stay local to Game Logic when component interfaces remain unchanged.

### SCENARIO 1: Verify a game-rule change in isolation

**Scenario ID:** `GAME-STORY-005-S1`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Testability and Maintainability; `docs/architecture/08-cross-cutting-concepts.md` — Testing; `docs/architecture/10-quality-requirements.md` — QT-4.

**GIVEN** a representative Game Logic rule change that uses existing component interfaces\
**WHEN** a developer verifies the changed rule with a headless unit test using an in-memory board\
**THEN** the test verifies the changed behavior without launching Tkinter or modifying Board Management or the UI.

## FE — Not applicable

This story protects the UI boundary without adding player interaction or presentation behavior. Existing FE scenarios cover event translation and rendering (`docs/architecture/05-building-block-view.md` — User Interface; `docs/architecture/08-cross-cutting-concepts.md` — Separation of Concerns).

## GAME-BE-005.1 — Keep component responsibilities and dependencies separate

**Story ID:** GAME-BE-005.1\
**Parent Story:** `GAME-STORY-005`\
**Dependencies:** `BOARD-STORY-001`, `GAME-STORY-001`\
**Architecture references:** `docs/architecture/02-constraints.md` — SC-3; `docs/architecture/05-building-block-view.md` — Relationships and Dependency Directions; `docs/architecture/08-cross-cutting-concepts.md` — Separation of Concerns; `docs/architecture/diagrams/c4-component.puml`.

AS A developer\
I WANT each component to use only its documented dependencies and own its assigned behavior\
SO THAT internal changes do not force unrelated components to change.

### SCENARIO 1: Inspect component responsibilities and dependency direction

**Scenario ID:** `GAME-BE-005.1-S1`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Component Descriptions; Relationships and Dependency Directions; `docs/architecture/10-quality-requirements.md` — QM-3; `docs/architecture/diagrams/c4-component.puml`.

**GIVEN** the Board Management, Game Logic, and UI components are available for review\
**WHEN** a reviewer inspects each component’s responsibilities, imports, and calls\
**THEN** the only direct dependencies between these components are UI → Game Logic and Game Logic → Board Management. Board Management owns the grid and adjacent-mine counts, Game Logic owns game rules and session state, and the UI translates input and renders state without accessing Board Management directly.

### SCENARIO 2: Internal changes stay within their owning component

**Scenario ID:** `GAME-BE-005.1-S2`\
**Architecture references:** `docs/architecture/05-building-block-view.md` — Testability and Maintainability; `docs/architecture/10-quality-requirements.md` — QM-1, QM-2.

**GIVEN** a representative change to the Board’s internal grid representation that preserves its interface, and a separate change limited to how a revealed cell is drawn\
**WHEN** a reviewer checks each change independently for effects on callers and dependencies\
**THEN** the grid change requires no Game Logic or UI change, and the drawing change requires no Game Logic or Board Management change.

## GAME-INFRA-005.1 — Detect Tkinter imports in logic components

**Story ID:** GAME-INFRA-005.1\
**Parent Story:** `GAME-STORY-005`\
**Dependencies:** Reuses `BOARD-INFRA-001.1` for the Docker build-and-test environment and `GAME-INFRA-002.1` for the headless test setup.\
**Architecture references:** `docs/architecture/02-constraints.md` — TC-4; `docs/architecture/05-building-block-view.md` — Testability and Maintainability; `docs/architecture/10-quality-requirements.md` — QM-4; `docs/architecture/11-risks-and-technical-debts.md` — R-1: Component Boundary Erosion.

AS A developer\
I WANT misplaced Tkinter imports to be flagged during development\
SO THAT Board Management and Game Logic remain testable without a display.

### SCENARIO 1: Flag a Tkinter import in either logic component

**Scenario ID:** `GAME-INFRA-005.1-S1`\
**Architecture references:** `docs/architecture/02-constraints.md` — TC-4; `docs/architecture/10-quality-requirements.md` — QM-4; `docs/architecture/11-risks-and-technical-debts.md` — R-1.

**GIVEN** a candidate change adds a Tkinter import to Board Management or Game Logic; check each separately and use a UI-only Tkinter import as a comparison\
**WHEN** the change is reviewed or checked by static analysis\
**THEN** each logic-component import is flagged as a TC-4 violation, while the UI-only import is not flagged by this rule.

**Infrastructure scope:** Reuse the Docker build-and-test environment (BOARD-INFRA-001.1) and in-memory board. The existing synchronous call path is unchanged; no new event handling, persistence, runtime monitoring, or CI service is required. Findings are reported through the review or static check.

## Verification and coverage

Use a representative rule change to verify **QT-4**, inspect component ownership and change impact for **QM-1–QM-3**, and use candidate diffs to verify **QM-4** and the **R-1** mitigation. This bundle does not add a gameplay rule or repeat approved tests for reveal, flagging, initialization, or headless suite execution.

---

# GAME-STORY-006: Flag count tracking

**Story ID:** GAME-STORY-006\
**Domain:** GAME · **Priority:** Bonus · **Status:** Defined\
**Dependencies:** GAME-STORY-001, GAME-STORY-003\
**Architecture references:** Chapter 5 — Game Logic;
Chapter 8 — Testing and Separation of Concerns.

## Original story

AS A player\
I WANT Game Logic to provide the current number of placed flags\
SO THAT the current flag count is available for presentation.

## SCENARIO 1: Initial flag count

**Scenario ID:** `GAME-STORY-006-S1`

**GIVEN** a newly initialized game\
**WHEN** the current flag count is requested\
**THEN** Game Logic returns zero.

## SCENARIO 2: Flag count follows player actions

**Scenario ID:** `GAME-STORY-006-S2`

**GIVEN** an active game with no placed flags\
**WHEN** the player places flags on two distinct hidden cells
and subsequently removes one flag\
**THEN** the flag count reports one, two and one respectively
after the three actions.

## Scope and verification

Expose the count through a read-only `GameState.flag_count`
property. Count both correctly and incorrectly placed flags.
Do not introduce duplicate mutable state.

No UI change is required.
Verify both scenarios with headless pytest tests.
Reuse existing Docker and CI infrastructure.

---

# GAME-STORY-007: Remaining safe cell count

**Story ID:** GAME-STORY-007\
**Domain:** GAME · **Priority:** Bonus · **Status:** Defined\
**Dependencies:** GAME-STORY-001, GAME-STORY-002\
**Architecture references:** Chapter 5 — Game Logic;
Chapter 8 — Testing and Separation of Concerns.

## Original story

AS A player\
I WANT Game Logic to provide the number of unrevealed safe cells\
SO THAT the remaining progress toward winning is available
for presentation.

## SCENARIO 1: Initial remaining safe cell count

**Scenario ID:** `GAME-STORY-007-S1`

**GIVEN** a newly initialized game with known dimensions
and mine count\
**WHEN** the remaining safe cell count is requested\
**THEN** the result equals the total number of cells minus
the number of mines.

## SCENARIO 2: Remaining safe cell count follows reveals

**Scenario ID:** `GAME-STORY-007-S2`

**GIVEN** a deterministic board with known mine positions\
**WHEN** safe cells are revealed through individual and
cascade reveal operations\
**THEN** the remaining safe cell count decreases by exactly
the number of newly revealed safe cells and reaches zero
when all safe cells are revealed.

## Scope and verification

Expose the count through a read-only
`GameState.remaining_safe_cells` property.

Flagged safe cells remain unrevealed and must be counted.
Mine cells must never be included.
The query must not modify the board or game state.
Do not expose individual hidden mine positions.

No UI change is required.
Verify both scenarios with headless pytest tests and
controlled mine layouts.
Reuse existing Docker and CI infrastructure.
