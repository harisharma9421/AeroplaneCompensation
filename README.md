# Indian Flight Compensation and Booking Platform

An intelligent aviation platform for Indian flight search, simulated booking, DGCA-related compensation prediction, airline analytics, and explainable machine learning.

## Project Overview

The platform combines a React frontend, FastAPI backend, and Python ML service modules. Passengers can search flights, generate simulated tickets, track booking status, simulate disruptions, and run model-backed compensation predictions. The compensation decision path is intentionally model-first: business predictions come from serialized trained ML pipelines, not hardcoded compensation rules.

## Features

- Flight search through free aviation APIs: AviationStack, OpenSky Network, FlightLabs, and AeroDataBox via RapidAPI free tier
- Local simulated booking from real flight snapshots, PNR generation, ticket generation, booking history, cancellation and delay simulation
- ML compensation prediction for eligibility probability, range category, amount, and confidence
- Explainable AI with SHAP where available and perturbation fallback
- Airline, route, explainability, and admin analytics APIs
- Training pipeline with Dual-Headed DNN, Random Forest, Gradient Boosting, Logistic/Ridge baseline, optional XGBoost/CatBoost/LightGBM, and Stacking Ensemble
- Optional XGBoost, CatBoost, and LightGBM support when installed
- Model-status endpoint, feature-vector logs, probability logs, inference timing logs, and trace IDs
- Unit, integration, API, ML, frontend-contract, and load-smoke tests

## System Architecture

```text
React + Tailwind Frontend
        |
        v
FastAPI Backend API
        |
        +-- Flight Search / Booking / Analytics Services
        |
        v
Python ML Service Modules
        |
        v
Serialized sklearn model bundle
```

Recommended production split:

```text
Frontend -> Node/Spring API Gateway -> Python FastAPI ML Service -> Saved Model
```

This repository keeps the API gateway and ML service in FastAPI for a clean college/portfolio demonstration.

## Tech Stack

### Frontend

- React 18
- Vite
- Tailwind CSS
- React Router
- TanStack Query
- Framer Motion
- Axios
- Lucide React

### Backend

- Python FastAPI
- Pydantic
- SQLAlchemy
- MySQL-compatible schema
- JWT authentication
- Free aviation API proxy layer
- Local booking service backed by real flight snapshots

### Machine Learning

- pandas
- numpy
- scikit-learn
- matplotlib
- SHAP
- joblib/pickle model serialization
- Optional: XGBoost, CatBoost, LightGBM

## APIs Used

- AviationStack free tier via `AVIATIONSTACK_ACCESS_KEY`
- OpenSky Network for supported live/historical airport movements
- FlightLabs free tier via `FLIGHTLABS_ACCESS_KEY`
- AeroDataBox via RapidAPI free tier via `RAPIDAPI_KEY`

Paid-only or commercial booking APIs are not required. Booking is simulated and stored locally.

## Folder Structure

```text
backend/
  config/          runtime settings
  controllers/     controller layer placeholder for production split
  middleware/      middleware layer
  models.py        ORM models
  repositories/    data access helpers
  routes/          route layer placeholder for production split
  services/        service layer
  validators/      request validators
  utils/           backend utilities
  main.py          FastAPI entry point
  inference.py     ML inference adapter
  booking.py       booking and ticket APIs
  analytics.py     airline and model analytics APIs

frontend/src/
  components/
  context/
  hooks/
  lib/
  pages/
  services/
  animations/
  index.css

ml_service/
  datasets/
  preprocessing/
  training/
  inference/
  evaluation/
  explainability/
  saved_models/

models/
  artifacts/
  preprocessing.py
  train.py

data/
  generate_dataset.py
  dataset.csv

tests/
  unit/
  integration/
  api_tests/
  frontend_tests/
  load_tests/
  ml_tests/
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
cd frontend
npm install
```

## Environment Variables

Backend:

```env
JWT_SECRET=change-me
JWT_EXP_DAYS=7
DB_HOST=localhost
DB_PORT=3306
DB_USER=skyclaim
DB_PASS=your-password
DB_NAME=skyclaim
FLIGHT_PROVIDER=auto
FLIGHT_MARKET=IN
AVIATIONSTACK_ACCESS_KEY=
FLIGHTLABS_ACCESS_KEY=
RAPIDAPI_KEY=
AERODATABOX_RAPIDAPI_HOST=aerodatabox.p.rapidapi.com
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
LOG_LEVEL=INFO
```

Frontend:

```env
VITE_API_URL=http://localhost:8000
```

## Database Setup

The SQL schema is in `database/schema.sql`.

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
```

The booking simulation stores demo bookings in memory. Auth/history use the configured SQL database.

## ML Training

Generate data and train:

```bash
python data\generate_dataset.py
python models\train.py
```

Equivalent ML-service wrappers:

```bash
python ml_service\datasets\generate_dataset.py
python ml_service\training\train.py
```

Training outputs:

- `models/artifacts/compensation_model.pkl`
- `models/artifacts/training_metrics.json`
- `models/feature_importance.png`
- `models/confusion_matrix.png`

## API Documentation

Start the backend:

```bash
uvicorn backend.main:app --reload
```

Open:

- Swagger: `http://localhost:8000/docs`
- Health: `GET /health`
- Model status: `GET /api/model-status`

Core APIs:

- `GET /api/flights/search`
- `GET /api/booking/search`
- `POST /api/booking/book`
- `GET /api/booking/history`
- `GET /api/booking/ticket/{pnr}`
- `POST /api/booking/simulate-delay`
- `POST /api/booking/simulate-cancellation`
- `POST /predict`
- `POST /explain`
- `GET /api/analytics/airlines`
- `GET /api/analytics/routes`
- `GET /api/analytics/explainability`
- `GET /api/analytics/admin`

Example prediction request:

```bash
curl -X POST http://localhost:8000/predict ^
  -H "Content-Type: application/json" ^
  -d "{\"airline\":\"IndiGo\",\"source_airport\":\"DEL\",\"destination_airport\":\"BLR\",\"distance_km\":1740,\"delay_minutes\":420,\"delay_reason\":\"technical\",\"ticket_price\":9200}"
```

## Testing

Run backend and ML tests:

```bash
pytest tests -q
```

Run ML proof script:

```bash
python scripts\verify_ml_predictions.py
```

Build frontend:

```bash
cd frontend
npm.cmd run build
```

## Deployment

Backend:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

Frontend:

```bash
cd frontend
npm.cmd run build
```

Deploy `frontend/dist` to Vercel/Netlify/static hosting and the backend to Render/Railway/Fly.io/Azure. Configure `VITE_API_URL` to point to the deployed backend.

## Screenshots

Add screenshots here:

- Landing page
- Flight search and booking
- Prediction result
- Analytics dashboard
- Explainability dashboard

## Future Enhancements

- Persistent booking tables with normalized passengers, segments, tickets, and operations
- Separate Node/Spring gateway in front of FastAPI ML service
- Real payment sandbox
- Airline claim document generation
- Celery/RQ batch training jobs
- Model registry and experiment tracking
- Playwright browser E2E suite

## Contributors

- Project owner
- AI-assisted engineering and audit support
