# Backend container — FastAPI + TensorFlow + LangChain
#
# Build from the project root:
#   docker build -f deployment/Dockerfile -t dgca-backend .
# Run:
#   docker run -p 8000:8000 --env-file backend/.env dgca-backend
#
# The image trains the model at build time so the container ships ready-to-serve.

FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TF_CPP_MIN_LOG_LEVEL=2

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential git curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

COPY . /app

# Train once at build time so the container image contains the saved models.
RUN python data/generate_dataset.py \
 && python models/train.py

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
