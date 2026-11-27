FROM mcr.microsoft.com/playwright/python:v1.64.1-noble

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY runner/ /app/runner/

ENTRYPOINT ["python", "/app/runner/run_sandbox.py"]
