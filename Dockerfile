FROM python:3.12-slim

WORKDIR /app

# The launcher tests use these Debian base utilities and mock Docker and X11.
RUN for utility in bash awk chmod od rm tr; do command -v "$utility" || exit 1; done

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY scripts/run-kata-app.sh scripts/
COPY src/ src/
COPY tests/ tests/

CMD ["pytest", "tests/", "-v", "--tb=short"]
