FROM python:3.12-slim

# 🔒 create non-root user
RUN useradd -m sandboxuser
USER sandboxuser

WORKDIR /app

COPY runner.py /app/runner.py

ENTRYPOINT ["python", "runner.py"]
