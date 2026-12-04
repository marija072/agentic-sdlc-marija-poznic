# 07 - Deployment View

## Deployment Environment

The Minesweeper application runs on a local desktop computer. Native execution
requires a desktop environment and Python with Tkinter support. Module 6 also
requires a local Docker deployment of the playable application (TC-7, ADR-002).
The Docker verification target is an Ubuntu desktop with XWayland. Runtime
requires no IP networking, external service, database, or cloud account.
Building or obtaining the image may require network access.

---

## Runtime Structure

In both deployment paths, Board Management, Game Logic, and the Tkinter UI
execute and communicate within one Python process on the player's machine.
The application starts no background service or worker process. The Docker
path uses local inter-process communication only for the Tkinter UI's
connection to the host display; it adds no communication channel between
application components.

**Native desktop execution**

```
┌─────────────────────────────────────────────────────┐
│                  Local Desktop Computer             │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │            Python Runtime                   │   │
│  │                                             │   │
│  │  ┌───────────────────────────────────────┐  │   │
│  │  │     Minesweeper Desktop Application   │  │   │
│  │  │                                       │  │   │
│  │  │  User Interface (Tkinter)             │  │   │
│  │  │  Game Logic (Python)                  │  │   │
│  │  │  Board Management (Python)            │  │   │
│  │  └───────────────────────────────────────┘  │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│  Operating System (Windows, macOS, or Linux)        │
└─────────────────────────────────────────────────────┘
```

The Python runtime sits between the application and the operating system.
Tkinter delegates window creation and event handling to the OS's native
display layer, which is why a desktop environment must be available.

**Local Docker deployment (Ubuntu with XWayland)**

```text
Ubuntu desktop host
  +-- Host XWayland (window output and player input)
  |          ^
  |          | authenticated local X11 Unix socket (bidirectional)
  |          v
  +-- Docker container (non-root application, networking disabled)
       +-- One Python process
            +-- User Interface (Tkinter; uses the display socket)
            +-- Game Logic
            +-- Board Management
```

---

## Starting the Application

Native startup requires two steps:

1. **Install dependencies.** Python (with Tkinter) must be present on the
   machine. On most systems Tkinter is bundled with the standard Python
   distribution. Additional Python packages, if any are introduced during
   implementation, can be installed with `pip`.

2. **Run the entry point.** Launch the application from the project
   directory, for example:

   ```bash
   python main.py
   ```

   The process starts, the Tkinter window opens, and the game is ready to
   play. When the player closes the window the process exits.

For Docker deployment, `docker build` must produce an application image and
`docker run` must start the same playable Tkinter application inside the
container. Require authenticated access to the host XWayland display, non-root
execution, and disabled Docker networking. Do not use privileged mode, host
IPC sharing, host networking, or unrestricted `xhost` access. Closing the
window must exit the application container. See ADR-002 for verification and
display trust limitations.

The existing `kata-tests` Docker build and run remain a separate, headless
pytest path used locally and by GitHub Actions. They require no display
access and do not verify application deployment.

---

## Relationship Between Application, Python Runtime, and Operating System

| Layer | Role |
|-------|------|
| Operating System | Provides the desktop environment, window management, and input event delivery (mouse, keyboard). The Docker path reaches the host display through the authenticated local socket. |
| Python Runtime | Executes the application code and provides the standard library, including the `tkinter` module. |
| Minesweeper Application | Runs entirely within the Python process. Tkinter calls translate into OS-level window and drawing operations. |

The application has no direct system calls of its own. All OS interaction
is mediated by the Python runtime and Tkinter.

---

## Why No External Infrastructure Is Required

The deployment model is intentionally minimal, in line with constraints
TC-3, TC-6, and SC-4:

- **No application server** — all three components run in a single local
  process. The application exposes no IP listener or HTTP endpoint. The
  Docker path uses the host's local display socket.
- **No database** — game state exists only in memory for the duration of
  a session. When the application exits, the state is discarded. Persistence
  was explicitly excluded from scope in Chapter 2 (SC-4).
- **No cloud infrastructure** — the application is self-contained on the
  player's machine. No external account, API key, or connection is needed.
- **No container required for native use** — running a Python script from
  the project directory remains sufficient once Python and Tkinter are
  available. Local Docker deployment is an additional Module 6 requirement.
