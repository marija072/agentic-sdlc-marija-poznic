# Minesweeper

An interactive desktop implementation of the Minesweeper kata,
developed as the final project for the **Agentic SDLC:
Building a Software Factory** course.

The project extends the original mine-counting kata into a
complete playable desktop game and demonstrates an end-to-end
AI-assisted software development lifecycle.

## Features

- Random mine placement and adjacent mine counting.
- Left-click cell reveal.
- Right-click flag placement and removal.
- Automatic cascade reveal of zero-count cells.
- Win and loss detection.
- Complete mine visibility after a loss.
- Input rejection after the game ends.
- New Game without restarting the application.
- Native and containerized desktop execution.
- In-memory game state without external services.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Application implementation |
| Tkinter | Graphical user interface |
| pytest | Automated testing |
| Docker | Application and test environments |
| GitHub Actions | CI/CD |
| pre-commit | Code quality and verification |
| arc42 | Architecture documentation |
| PlantUML | Architecture diagrams |
| Sphinx and MyST | Documentation website |
| Kiro and OpenCode | AI-assisted development |

## Architecture

The application consists of three main components:

- **Board Management:** manages mines, adjacent mine counts,
  coordinates and cell states.
- **Game Logic:** processes player actions, cascade reveal,
  flags, game outcomes and initialization.
- **User Interface:** renders the game state and handles
  player interaction through Tkinter.

The dependency direction is:

    User Interface -> Game Logic -> Board Management

The application runs locally in a single Python process.
No server, database or cloud service is required.

## Native Execution

Requirements: Python 3.12 with Tkinter support and a graphical
desktop environment.

From the repository root:

    python -m src

The default board contains three rows, four columns and two mines.

## How to Play

- Left-click a hidden cell to reveal it.
- Right-click a hidden cell to place a flag.
- Right-click a flagged cell to remove the flag.
- Reveal all safe cells to win.
- Revealing a mine ends the game.
- Select **New Game** to start a fresh session.

## Testing

Install the test dependencies:

    python -m pip install -r requirements.txt

Run the headless test suite:

    python -m pytest tests/ -v

Run all tests, including desktop tests, from a graphical session:

    RUN_TKINTER_TESTS=1 python -m pytest tests/ -v

Build and run the headless Docker test environment:

    docker build -t kata-tests .
    docker run --rm kata-tests

### Current Regression Results (issue #38)

| Environment | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Native desktop | 111 | 0 | 0 |
| Headless Docker | 75 | 36 | 0 |

Both runs include the 19 new launcher tests. Headless Docker intentionally
skips the 36 desktop tests.

### Historical Module 6 Regression Results

| Environment | Passed | Skipped | Failed |
|---|---:|---:|---:|
| Native desktop | 92 | 0 | 0 |
| Headless Docker | 56 | 36 | 0 |

Desktop tests are intentionally skipped in the headless
environment. All 92 tests passed in the native environment.

Manual gameplay verification was also performed in native
and containerized desktop sessions.

## Documentation

The documentation includes all 12 arc42 chapters, architecture
diagrams, approved user stories, acceptance scenarios and
verification evidence.

Documentation website:

[ Minesweeper Documentation ](https://marija072.github.io/agentic-sdlc-marija-poznic/)

## Project Structure

    .
    |-- src/
    |   |-- __main__.py
    |   |-- board.py
    |   |-- game.py
    |   `-- ui.py
    |-- tests/
    |-- docs/
    |   |-- architecture/
    |   |-- user-stories/
    |   |-- verification/
    |   |-- conf.py
    |   |-- index.rst
    |   |-- Makefile
    |   `-- requirements.txt
    |-- scripts/
    |-- .github/workflows/
    |-- .kiro/agents/
    |-- .opencode/agents/
    |-- Dockerfile
    |-- Dockerfile.app
    |-- requirements.txt
    |-- README.md
    `-- LICENSE

## Docker application deployment

From the repository root:

```bash
docker build -f Dockerfile.app -t kata-app .
```

`kata-app` runs the Tkinter application via `python -m src` and defaults
to the non-root `minesweeper` user in the image. Use the launcher below
for desktop access; it overrides that default to avoid sharing the
host desktop user's UID. The image is separate from the headless
`kata-tests` image and GitHub Actions test workflow.

To check the Python and Tk runtime without opening a window:

```bash
docker run --rm --network none --entrypoint python kata-app \
  -c 'import sys, tkinter; print(sys.version.split()[0], tkinter.TkVersion)'
```

### Run on the local Ubuntu/XWayland desktop

Run from a local Linux X11 or XWayland session with `xauth` and a local,
rootful Docker daemon without user namespace remapping. Supported `DISPLAY`
forms are `:N`, `:N.screen`, `unix:N`, and `unix:N.screen`; the launcher strips
the `unix` prefix and rejects remote or malformed values. The display must
have a filesystem socket at `/tmp/.X11-unix/XN` and a readable `XAUTHORITY`
file (or `~/.Xauthority`). The socket must allow its owning group to connect,
as mode `0775` does on the verified host.

```bash
bash scripts/run-kata-app.sh
```

The launcher requires exactly one valid local MIT-MAGIC-COOKIE-1 record for
this host and display (including XWayland records with an empty display
field). It gives the container the host's hostname so the X11 client can
match the `FamilyLocal` record without wildcard authorization. The launcher
keeps the temporary authorization file in a private directory under `/tmp`,
mounts it and only the selected display socket read-only, and removes the
temporary directory on exit. It leaves the original Xauthority file unchanged
and never displays the cookie.

The host UID/GID no longer needs to be `1000:1000`. The launcher reads the
host UID, primary GID, and supplementary groups and selects a non-root
application UID and primary GID that avoid those IDs. It adds only the
socket's owning GID as a supplementary group so the application can connect
without inheriting the host UID's `SI:localuser` allowance.

A short-lived setup container grants only the `CHOWN` capability to
assign the temporary credential file to the selected UID/GID without
changing its `0600` permissions. Its only bind mount is that temporary
file; it never mounts the display socket or the host Xauthority file.
The application mounts the credential read-only.

The application runs `python -m src` with networking disabled, private
IPC, all capabilities dropped, and `no-new-privileges` enabled. Neither
container publishes ports, uses privileged mode, or makes `xhost`
changes. Do not relax host display controls if authorization fails.
This procedure assumes the X server does not independently authorize
the application UID or all local clients. Use only a trusted image
and desktop session (ADR-002).

Rootless Docker, user namespace remapping, remote Docker daemons, and
sessions without a local X11 filesystem socket are outside the supported
setup. Host socket permissions, authorization formats, and display access
policies can vary. Xorg-only setups and other host platforms were not
verified for issue #38.

### Manual deployment verification (issue #38)

On Ubuntu 22.04 with XWayland, the GUI launched successfully with both the
standard `:N` and the `unix:N` form of `DISPLAY`. Closing the application
removed the container and the temporary credential directory.

### Historical manual deployment verification (issue #14)

Verified on Ubuntu 22.04 with XWayland (`DISPLAY=:0`):

- **BOARD-INFRA-001.4-S2 — Pass.** A valid cookie opened the game.
  Left-click, right-click, and New Game worked. Inspection confirmed a
  single `python -m src` process, UID and primary GID `10001:10001`,
  supplementary GID `1000`, and exactly two read-only mounts: the X11
  socket and the scoped credential file. Networking was `none`, IPC
  was private, privileged mode was off, no ports were published, all
  capabilities were dropped, and `no-new-privileges` was enabled. No
  credentials appeared in the application logs.
- **BOARD-INFRA-001.4-S3 — Pass.** Closing the window stopped and
  removed the container and removed the temporary authorization directory.
- **BOARD-INFRA-001.4-S4 — Pass.** A missing socket, a missing
  authorization file, and an incorrect cookie each exited with status
  `1` without opening a playable window or leaving a running container.
  XWayland rejected the incorrect cookie, and host access controls
  remained unchanged.

The original host UID matched the existing `SI:localuser` rule, so it
could connect even with an incorrect cookie. The distinct application
UID removed that bypass but initially got `EACCES` on the `0775` socket.
Adding the socket's owning GID restored Unix socket access without
restoring the UID-based authorization bypass.

## Course Progress

- [x] Module 1: Git — workflow agent
- [x] Module 2: Software Architecture — arc42 design agent
- [x] Module 3: Software Requirements — user story derivation agent
- [x] Module 4: CI/CD — deployment pipeline agent
- [x] Module 5: TDD/BDD — multi-agent test system
- [x] Module 6: Final Project — individual kata using all agents

## Author

**Marija Poznic — E2 47/2026**

Agentic SDLC: Building a Software Factory

## License

This project is licensed under the MIT License.
