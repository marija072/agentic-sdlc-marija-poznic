#!/usr/bin/env bash
set -e

# Run when source, test, build, or infrastructure files are staged
# (Added, Copied, Modified, Renamed, or Deleted).
STAGED=$(git diff --cached --name-only --diff-filter=ACMRD | grep -E '(^src/|^tests/|^Dockerfile$|^requirements\.txt$|^\.dockerignore$|^scripts/run-kata-app\.sh$|^scripts/hooks/docker-test\.sh$|^\.github/workflows/ci\.yml$|^\.pre-commit-config\.yaml$)' || true)

if [ -z "$STAGED" ]; then
    exit 0
fi

if [ ! -f "Dockerfile" ]; then
    echo "❌ Dockerfile not found. Cannot build or verify the Docker image."
    exit 1
fi

echo "🐳 Building Docker image and running tests..."

if ! docker build -t kata-tests-precommit . -q > /dev/null 2>&1; then
    echo "❌ Docker build failed. Fix the build before committing."
    exit 1
fi

# BOARD-INFRA-001.1-S1: verify pytest is installed and app directories exist.
echo "🔍 Verifying image contents (BOARD-INFRA-001.1-S1)..."

if ! docker run --rm --entrypoint python kata-tests-precommit -m pytest --version > /dev/null 2>&1; then
    echo "❌ pytest not installed in image."
    exit 1
fi

if ! docker run --rm --entrypoint python kata-tests-precommit -c "
import sys, os
missing = [p for p in ['/app/src', '/app/tests'] if not os.path.isdir(p)]
if missing:
    print('Missing directories: ' + ', '.join(missing))
    sys.exit(1)
" > /dev/null 2>&1; then
    echo "❌ Required directories /app/src and /app/tests missing in image."
    exit 1
fi

echo "✅ Image contents verified."

# BOARD-INFRA-001.1-S2: Run all tests headlessly inside Docker.
# Exit code 0 required; exit code 5 (no tests collected) fails the hook.
if ! docker run --rm kata-tests-precommit; then
    echo "❌ Tests failed inside Docker. Fix tests before committing."
    exit 1
fi

echo "✅ All tests passed."
