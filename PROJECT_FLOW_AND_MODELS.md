# Project Flow and Model Inventory

## Project Name

Indian Flight Compensation and Booking Platform

## Project Summary

This project is an aviation compensation and booking platform. It allows users to search flights, simulate bookings, submit flight disruption details, and receive an ML-backed compensation prediction based on Indian flight compensation factors. The system is built with a React frontend, FastAPI backend, SQL database schema, and a Python machine-learning pipeline.

The main prediction path is model-first. The backend does validation and formatting, but eligibility, compensation amount, confidence, and explanation factors come from the trained serialized ML bundle stored in `models/artifacts/compensation_model.pkl`.

## High-Level Architecture

```text
User
  |
  v
React Frontend
  |
  v
FastAPI Backend
  |
  +--> Authentication and user session APIs
  |
  +--> Flight search and simulated booking APIs
  |
  +--> Analytics and history APIs
  |
  v
ML Inference Layer
  |
  v
Serialized Trained Model Bundle
  |
  v
Prediction response, explanation, and saved history
```

## Main Folder Flow

```text
frontend/
  React application used by passengers and authenticated users.

backend/
  FastAPI application, API routes, authentication, booking logic,
  analytics, inference adapter, database models, and security helpers.

models/
  Core ML training code, preprocessing contract, DNN wrapper,
  trained artifacts, metrics, feature importance, and confusion matrix.

ml_service/
  Wrapper modules around dataset generation, preprocessing, training,
  inference, evaluation, and explainability.

data/
  Synthetic/structured dataset generation and dataset CSV.

database/
  SQL schema, seed, reset, and initialization scripts.

tests/
  Unit, integration, API, ML, frontend-contract, and load-smoke tests.

deployment/
  Docker, Render, and Vercel deployment configuration.
```

## User-Facing Project Flow

```text
1. User opens the React frontend.
2. User can browse public pages such as Landing, About, Blog, Flights,
   and DGCA Guidelines.
3. User signs up or logs in.
4. Authenticated user accesses protected pages:
   - Dashboard
   - Result
   - History
   - Chat
5. User enters flight disruption details in the dashboard.
6. Frontend sends the request to the FastAPI backend.
7. Backend validates the request using Pydantic schemas and validators.
8. Backend sends normalized flight data to the ML inference layer.
9. ML layer loads the trained model bundle and generates:
   - eligibility decision
   - eligibility probability
   - compensation amount
   - compensation range category
   - confidence score
   - top contributing factors
10. Backend returns the prediction to the frontend.
11. Frontend displays the result to the user.
12. If the user is authenticated, prediction history is persisted.
```

## Backend API Flow

```text
FastAPI app: backend/main.py
  |
  +--> /health
  |     Basic service health check.
  |
  +--> /meta
  |     Project and model metadata.
  |
  +--> /api/model-status
  |     Current trained model status and metrics.
  |
  +--> /predict
  |     Main ML compensation prediction endpoint.
  |
  +--> /explain
  |     Prediction plus explanation text.
  |
  +--> /chat
  |     Chat/explanation endpoint using ML result and optional Groq assistant.
  |
  +--> /auth/*
  |     Signup, login, and current-user APIs.
  |
  +--> /history/*
  |     Persisted prediction history APIs.
  |
  +--> /api/flights/*
  |     Flight search/status/airport APIs.
  |
  +--> /api/booking/*
  |     Simulated booking, ticket, history, delay, and cancellation APIs.
  |
  +--> /api/analytics/*
        Airline, route, explainability, and admin analytics APIs.
```

## ML Training Flow

```text
1. Dataset is generated.
   Source:
     data/generate_dataset.py
     ml_service/datasets/generate_dataset.py

2. Raw records are normalized into a stable feature contract.
   Source:
     models/preprocessing.py

3. Training pipeline runs.
   Source:
     models/train.py
     ml_service/training/train.py

4. Multiple candidate model families are trained/evaluated.

5. Best-performing candidate is selected.

6. Final bundle is saved.
   Output:
     models/artifacts/compensation_model.pkl

7. Training metrics are saved.
   Output:
     models/artifacts/training_metrics.json

8. Visual artifacts are generated.
   Output:
     models/feature_importance.png
     models/confusion_matrix.png
```

## ML Inference Flow

```text
Prediction request
  |
  v
backend/main.py /predict
  |
  v
backend/inference.py predict_one()
  |
  +--> Load compensation_model.pkl
  |
  +--> Load training_metrics.json
  |
  +--> Normalize request using models/preprocessing.py
  |
  +--> Validate numeric and boolean ranges
  |
  +--> classifier.predict_proba()
  |
  +--> regressor.predict()
  |
  +--> category_model.predict()
  |
  +--> Generate SHAP explanation if supported
  |
  +--> Fall back to perturbation explanation if SHAP is unavailable
  |
  v
PredictionResult
  |
  v
API response and optional history persistence
```

## Features Used by the ML Model

The model uses 28 total input features.

### Numeric Features

- `delay_minutes`
- `departure_delay_minutes`
- `arrival_delay_minutes`
- `cancellation`
- `cancellation_notice_hours`
- `overbooking`
- `denied_boarding`
- `distance_km`
- `ticket_price`
- `day_of_week`
- `alternative_flight_offered`
- `airline_delay_index`
- `airport_congestion_score`
- `seasonal_risk_factor`
- `weather_severity_score`
- `historical_route_risk`
- `peak_hour_risk`
- `holiday_travel_factor`
- `cancellation_probability_index`

### Categorical Features

- `airline`
- `source_airport`
- `destination_airport`
- `delay_reason`
- `flight_time`
- `passenger_type`
- `domestic_international`
- `weather_condition`
- `refund_status`

## Target Outputs

The ML system predicts three main outputs:

- `compensation_eligibility`: whether the passenger is likely eligible.
- `compensation_amount`: estimated compensation amount in INR.
- `compensation_range_category`: range category such as none, low, medium, or high.

## Models Used in the Project

### Final Selected Model

The currently saved trained artifact uses:

```text
Model used: StackingEnsemble
Model type: StackingClassifier
Artifact: models/artifacts/compensation_model.pkl
Metrics: models/artifacts/training_metrics.json
```

This is the active model used by backend inference.

### Models Trained or Evaluated

The training pipeline evaluates these model families:

| Model Name | Purpose | Used For |
|---|---|---|
| Dual-Headed DNN | Neural-network style wrapper | Joint eligibility and amount modeling candidate |
| Random Forest Classifier | Classification | Compensation eligibility |
| Random Forest Regressor | Regression | Compensation amount |
| Gradient Boosting Classifier | Classification | Compensation eligibility and range category |
| Gradient Boosting Regressor | Regression | Compensation amount |
| Logistic Regression | Classification baseline | Compensation eligibility |
| Ridge Regression | Regression baseline | Compensation amount |
| Stacking Classifier | Ensemble classification | Final selected eligibility model |
| Stacking Regressor | Ensemble regression | Compensation amount in the ensemble pipeline |
| XGBoost Classifier/Regressor | Optional boosted-tree candidate | Used only if `xgboost` is installed |
| CatBoost Classifier/Regressor | Optional boosted-tree candidate | Used only if `catboost` is installed |
| LightGBM Classifier/Regressor | Optional boosted-tree candidate | Used only if `lightgbm` is installed |

### Final Ensemble Composition

The stacking ensemble uses multiple base learners:

```text
Classification stack:
  - Random Forest Classifier
  - Gradient Boosting Classifier
  - Logistic Regression
  - Logistic Regression final estimator

Regression stack:
  - Random Forest Regressor
  - Gradient Boosting Regressor
  - Ridge Regression
  - Ridge Regression final estimator
```

### Category Model

In addition to eligibility and amount models, the bundle also stores:

```text
Category model: GradientBoostingClassifier
Purpose: Predict compensation_range_category
```

### Optional Models Status

In the current training metrics, the optional libraries were skipped:

```text
XGBoost: skipped
CatBoost: skipped
LightGBM: skipped
```

They are supported by the code but were not active in the current saved artifact because the packages were not installed during training.

## Current Training Metrics

From `models/artifacts/training_metrics.json`:

```text
Model loaded status: true
Model used: StackingEnsemble
Model type: StackingClassifier
Training accuracy: 0.683625
Validation accuracy: 0.655
Validation precision: 0.8032854776366648
Validation recall: 0.6818607921256152
Validation F1: 0.7376093294460642
Validation ROC AUC: 0.6819106588479251
Dataset size: 60000
Feature count: 28
Last training timestamp: 2026-05-21T03:55:56.017153+00:00
```

## Explainability Flow

```text
1. Backend receives prediction request.
2. Model predicts eligibility probability and amount.
3. Inference layer attempts SHAP explanation.
4. SHAP is used for tree models such as:
   - GradientBoostingClassifier
   - RandomForestClassifier
5. If SHAP is unavailable or unsupported for the selected model,
   perturbation-based explanation is used.
6. Top contributing features are returned in the API response.
```

## AI Assistant Model

The chat/explanation assistant can use Groq's OpenAI-compatible API when `GROQ_API_KEY` is configured.

```text
Default assistant model: llama-3.1-8b-instant
Environment variable: GROQ_MODEL
Source: backend/langchain_assistant.py
```

This assistant does not replace the ML compensation model. It only explains or summarizes results and is instructed not to contradict the trained ML prediction.

## Backend Data and API Models

The backend also uses non-ML models for validation and persistence.

### Pydantic Models

Used for API request/response validation:

- `FlightInput`
- `PredictionResponse`
- `ExplainResponse`
- `ChatRequest`
- Auth request/response bodies
- Booking request bodies
- Flight search and booking request bodies

Main source files:

```text
backend/schemas.py
backend/auth.py
backend/booking.py
backend/flights.py
```

### SQLAlchemy ORM Models

Used for database persistence:

- `User`
- `Prediction`

Main source file:

```text
backend/models.py
```

Related SQL schema:

```text
database/schema.sql
```

## Frontend Flow

```text
frontend/src/App.jsx
  |
  +--> /
  |     Landing page
  |
  +--> /about
  |     About page
  |
  +--> /login
  |     User login
  |
  +--> /signup
  |     User registration
  |
  +--> /blog
  |     Blog/info page
  |
  +--> /flights
  |     Flight search and booking interface
  |
  +--> /dgca-guidelines
  |     DGCA information page
  |
  +--> /dashboard
  |     Protected compensation prediction input flow
  |
  +--> /result
  |     Protected prediction result page
  |
  +--> /history
  |     Protected prediction history page
  |
  +--> /chat
        Protected chat/explanation page
```

## External APIs Used

The flight search and aviation data layer can use:

- AviationStack
- OpenSky Network
- FlightLabs
- AeroDataBox via RapidAPI

Booking is simulated locally and does not require a paid airline booking API.

## End-to-End Prediction Example

```text
User fills flight delay form
  |
  v
React sends POST /predict
  |
  v
FastAPI validates FlightInput
  |
  v
backend.inference normalizes features
  |
  v
StackingEnsemble predicts eligibility probability
  |
  v
Regressor estimates compensation amount
  |
  v
Category model predicts compensation range
  |
  v
Explanation layer returns top factors
  |
  v
Result is shown in frontend and optionally saved in history
```

## Important Artifacts

```text
models/artifacts/compensation_model.pkl
  Serialized trained model bundle.

models/artifacts/training_metrics.json
  Model selection results, metrics, skipped optional models, and metadata.

models/feature_importance.png
  Feature importance visualization.

models/confusion_matrix.png
  Classification confusion matrix.

data/dataset.csv
  Dataset used for training.
```

## Conclusion

The project combines a full-stack web application with a trained ML compensation prediction system. The active prediction model is a stacking ensemble, supported by preprocessing, validation, explainability, analytics, authentication, booking simulation, and history persistence. Optional advanced boosted-tree models are supported by the training pipeline, while the current saved artifact uses the selected `StackingEnsemble`.
