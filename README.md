# Agentic SDLC: Building a Software Factory

This repository contains the course project for **Agentic SDLC: Building a Software Factory** — a hands-on programme where each module produces a working AI agent that automates a phase of the software development lifecycle. By the end of the course the agents compose into an end-to-end software factory capable of taking a requirement from idea to deployed, tested code.

## Course Progress

- [x] Module 1: Git — workflow agent
- [x] Module 2: Software Architecture — arc42 design agent
- [x] Module 3: Software Requirements — user story derivation agent
- [ ] Module 4: CI/CD — deployment pipeline agent
- [ ] Module 5: TDD/BDD — multi-agent test system
- [ ] Module 6: Final Project — individual kata using all agents

## Module 4: CI/CD

The CI/CD infrastructure for the Minesweeper kata includes:

- CI/CD agent configurations for Kiro and OpenCode.
- Docker-based Python 3.12 build and test environment.
- GitHub Actions workflow with push and pull request triggers, path filtering, and minimal permissions.
- Docker-based pre-commit testing hook.

### Verification Status

- Docker image built successfully.
- Pytest ran inside the Docker container and collected no tests (exit code 5).
- Docker pre-commit hook configured and verified.
- The hook correctly blocks commits when pytest returns a non-zero exit code.
- GitHub Actions verification pending.

Full test execution and pipeline verification are deferred until Module 5, when the kata implementation and tests become available.

## Module 6: Build the Minesweeper application image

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

From a terminal in the graphical session, use a local `DISPLAY`
(for example `:0`), its X11 socket (for example `/tmp/.X11-unix/X0`),
and a readable `XAUTHORITY` file (or `~/.Xauthority`) with a valid local
cookie. This procedure requires `xauth`, local Docker, and host UID/GID
1000:1000. The socket must grant its owning group write permission to
connect, as mode `0775` does on the verified host.

```bash
bash scripts/run-kata-app.sh
```

The launcher selects one local MIT-MAGIC-COOKIE-1 record for this host and
display. It gives the container the host's hostname so the X11 client can
match the `FamilyLocal` record without wildcard authorization. The launcher
keeps the temporary authorization file in a private directory under `/tmp`,
mounts it and only the selected display socket read-only, and removes the
temporary directory on exit. It leaves the original Xauthority file unchanged
and never displays the cookie.

The application runs with UID and primary GID **10001:10001**. The
launcher reads the socket's owning GID with `stat` and adds it as a
supplementary group so the application can connect to the socket without
inheriting the host UID's `SI:localuser` allowance. XWayland still checks
the cookie.

A short-lived setup container grants only the `CHOWN` capability to
assign the temporary credential file to UID/GID 10001:10001 without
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

### Manual deployment verification (issue #14)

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
