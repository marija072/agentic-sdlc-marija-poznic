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

`kata-app` runs the Tkinter application via `python -m src` as the
non-root `minesweeper` user (UID/GID 1000). It is separate from the
headless `kata-tests` image and GitHub Actions test workflow.

To check the Python and Tk runtime without opening a window:

```bash
docker run --rm --network none --entrypoint python kata-app \
  -c 'import sys, tkinter; print(sys.version.split()[0], tkinter.TkVersion)'
```

For a desktop launch on the Ubuntu/XWayland target (`DISPLAY=:0`), the
application image is used with the local X11 socket and an already
provisioned Xauthority file that authorizes this container's X11 client.
Set `KATA_XAUTH` to the absolute path of that file, readable by UID 1000:

```bash
docker run --rm --network none \
  -e DISPLAY=:0 -e XAUTHORITY=/run/kata-display.xauth \
  --mount type=bind,source=/tmp/.X11-unix/X0,target=/tmp/.X11-unix/X0,readonly \
  --mount "type=bind,source=${KATA_XAUTH},target=/run/kata-display.xauth,readonly" \
  kata-app
```

Keep the credential file outside the repository and build context. Do not
copy it into the image or relax host display access controls. Host display
authorization, gameplay, and window closure still need to be verified under
`BOARD-INFRA-001.4-S2`.
