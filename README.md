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
