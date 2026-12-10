# 09 - Architecture Decisions

## ADR-001: Python and Tkinter for Minesweeper

### Status
Accepted

### Context
The Minesweeper project requires an application that allows a player
to interact with a game board, reveal cells, and identify mines.

The application should be simple to develop, easy to run locally,
and suitable for demonstrating software architecture concepts.

The original Minesweeper kata focuses on calculating the number
of neighboring mines for each cell. Our project will implement
this core functionality and extend it with an interactive game.

### Decision
We will develop Minesweeper as a desktop application using Python
for the game logic and Tkinter for the graphical user interface.

The application will be organized into three main components:

- Board Management: manages the board and neighboring mine counts.
- Game Logic: handles player moves and game rules.
- User Interface: displays the board and handles user interaction.

The application will hold all game state in memory for the duration
of a session. No persistence layer, database, or file storage is
required.

### Rationale
Python is suitable for implementing and testing the game logic
because its syntax is relatively simple and readable.

Tkinter is included with standard Python installations on many
systems and provides the graphical elements needed for a small
desktop application.

Separating the application into components will make the code
easier to understand, test, and maintain.

Holding state in memory is sufficient for a single-player game
with no requirement to save or resume sessions.

### Consequences

**Positive:**
- The application can run locally without a web server.
- The game logic can be tested independently of the interface.
- The architecture remains relatively simple.
- The project provides a clear example of component separation.
- No database or file system dependency is introduced.

**Negative:**
- The application will primarily target desktop environments.
- Tkinter offers fewer advanced interface features than some
  other GUI frameworks.
- The graphical interface requires a suitable desktop environment.
- Game state is not preserved between sessions.

---

> This decision is elaborated across the approved architecture
> documentation: technology choice in Chapter 4, component
> responsibilities in Chapter 5, and scope and persistence
> constraints in Chapter 2 (SC-3, SC-4).

---

## ADR-002: Local Linux Docker Deployment for the Tkinter Application

### Status
Accepted (project-level decision; does not imply instructor approval).

### Context
Module 6 requires the playable kata to run locally via `docker build` and
`docker run`. ADR-001 specifies a native Python/Tkinter desktop application
that needs a display. The existing headless Docker test image runs pytest
and does not demonstrate GUI deployment.

### Decision
- Preserve native desktop execution and ADR-001. Board Management, Game
  Logic, and the Tkinter UI remain in one Python process, with game state
  held only in memory.
- Target an Ubuntu desktop with XWayland for Docker deployment verification.
  Run the actual application as a non-root user, with Docker networking
  disabled, using authenticated X11 access over a local Unix socket to the
  host display. The socket carries display and input traffic; application
  components still communicate in-process.
- The launcher selects a non-root UID and primary GID that avoid the host
  UID, primary GID, and supplementary groups, and assigns the temporary
  credential to that same identity. The socket's owning GID is passed as
  a supplementary group for socket access.
- Expose only the required display socket and narrowly provisioned
  authorization material. Keep credentials out of images and logs. Do not
  use privileged mode, host IPC sharing, host networking, or unrestricted
  `xhost` access. If authentication fails, do not relax host access controls.
- Retain the separate headless `kata-tests` Docker path and its GitHub
  Actions checks.

### Consequences and Limitations
- **Security:** An authenticated X11 client may observe windows or input or
  inject events within the same X server, depending on server policy.
  XWayland does not guarantee isolation between its X11 clients. Use a
  trusted image in a trusted local desktop session. Read-only mounts do not
  restrict what the X11 protocol permits.
- **Portability:** The launcher requires a local X11/XWayland filesystem
  socket under `/tmp/.X11-unix`, socket access through its owning group,
  one matching `FamilyLocal` authorization record, and a local rootful
  Docker daemon without user namespace remapping. It accepts `:N`,
  `:N.screen`, `unix:N`, and `unix:N.screen`. Ubuntu 22.04 with XWayland is
  the verification target. Rootless Docker, user namespace remapping,
  remote Docker daemons, headless hosts, and macOS/Windows Docker Desktop
  are outside this setup; Xorg-only configurations were not verified for
  issue #38. Offline execution applies once the image is available;
  building or obtaining it may require network access.
- **Verification:** On the target desktop, verify that the image builds,
  the container runs non-root with networking disabled and without the
  prohibited privileges or sharing, the window opens and accepts player
  input, and closing it exits the container. Check that missing display
  access or authorization fails without weakening host controls. Headless
  CI and virtual-display smoke tests do not verify real host integration.
