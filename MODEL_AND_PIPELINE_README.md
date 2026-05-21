# Models, Deep Learning Concepts, and Complete Project Pipeline

## Project Overview

This project is an Indian flight compensation and booking platform. The user enters flight disruption details from the frontend, and the system predicts whether the passenger may be eligible for compensation, the estimated compensation amount, the compensation range category, confidence, and the main factors behind the prediction.

The project uses a full-stack flow:

```text
React Frontend
  -> FastAPI Backend
  -> Input Validation
  -> Feature Normalization
  -> Trained ML Model Bundle
  -> Prediction and Explanation
  -> Frontend Result Page
  -> Optional History Storage
```

## Complete User-to-Model Flow

```text
1. User opens the frontend.
2. User logs in or signs up.
3. User goes to the Dashboard page.
4. User enters flight details:
   - airline
   - source airport
   - destination airport
   - distance
   - delay minutes
   - cancellation status
   - cancellation notice hours
   - delay reason
   - ticket price
   - flight time
   - day of week
   - passenger type
   - overbooking status
   - denied boarding status
   - domestic/international type
   - weather condition
   - refund status
   - alternative flight offered
5. Frontend sends the payload to the backend using:
   POST /predict
6. Backend validates the request using Pydantic schemas.
7. Backend converts the request into a complete model feature record.
8. Missing derived features are filled using preprocessing logic.
9. The trained model bundle is loaded from:
   models/artifacts/compensation_model.pkl
10. The classifier predicts eligibility probability.
11. The regressor predicts compensation amount.
12. The category model predicts compensation range category.
13. Explainability logic calculates top contributing features.
14. Backend returns the final prediction response.
15. Frontend displays the prediction result to the user.
16. If the user is authenticated, prediction history is saved.
```

## Frontend to Backend Flow

The frontend service responsible for prediction is:

```text
frontend/src/services/predictionService.js
```

It sends:

```text
api.post("/predict", payload)
```

The backend endpoint is:

```text
backend/main.py
POST /predict
```

The request is validated using:

```text
backend/schemas.py
FlightInput
```

After validation, the backend calls:

```text
backend/inference.py
predict_one()
```

## Backend Prediction Pipeline

```text
POST /predict
  |
  v
FlightInput schema validation
  |
  v
body.to_record()
  |
  v
predict_one()
  |
  v
normalize_record()
  |
  v
range and boolean validation
  |
  v
classifier.predict_proba()
  |
  v
regressor.predict()
  |
  v
category_model.predict()
  |
  v
SHAP or perturbation explainability
  |
  v
PredictionResponse
```

## Input Features Used by the Model

The model uses 28 features.

### Numeric Features

| Feature | Why It Is Used |
|---|---|
| `delay_minutes` | Main indicator of disruption severity. |
| `departure_delay_minutes` | Captures delay at origin. |
| `arrival_delay_minutes` | Captures final passenger impact. |
| `cancellation` | Cancellation strongly affects compensation eligibility. |
| `cancellation_notice_hours` | Determines how early the user was informed. |
| `overbooking` | Relevant for denied boarding and compensation cases. |
| `denied_boarding` | Directly related to passenger compensation. |
| `distance_km` | Compensation may depend on travel distance. |
| `ticket_price` | Helps estimate realistic compensation amount patterns. |
| `day_of_week` | Captures weekday/weekend travel patterns. |
| `alternative_flight_offered` | Can reduce or change compensation eligibility. |
| `airline_delay_index` | Derived airline reliability/risk feature. |
| `airport_congestion_score` | Captures delay risk at busy airports. |
| `seasonal_risk_factor` | Captures season/weekend disruption behavior. |
| `weather_severity_score` | Captures disruption due to weather. |
| `historical_route_risk` | Captures risk based on route and distance. |
| `peak_hour_risk` | Captures morning/evening traffic pressure. |
| `holiday_travel_factor` | Captures travel pressure during holiday-like periods. |
| `cancellation_probability_index` | Derived risk score for cancellation-like cases. |

### Categorical Features

| Feature | Why It Is Used |
|---|---|
| `airline` | Different airlines may have different delay/cancellation behavior. |
| `source_airport` | Origin airport affects congestion and disruption probability. |
| `destination_airport` | Destination airport affects route risk and congestion. |
| `delay_reason` | Technical, weather, crew, ATC, and operational delays have different impact. |
| `flight_time` | Morning/evening flights may face more congestion. |
| `passenger_type` | Helps model passenger category patterns. |
| `domestic_international` | Domestic and international flights may differ in compensation behavior. |
| `weather_condition` | Helps estimate if weather caused or worsened disruption. |
| `refund_status` | Refund status is relevant for final entitlement interpretation. |

## Preprocessing Concepts Used

### 1. Feature Normalization

Source:

```text
models/preprocessing.py
```

The function `normalize_record()` ensures every input has the same feature structure before prediction.

Why it is used:

- To make frontend input compatible with the trained model.
- To fill missing derived values.
- To keep training and inference feature order identical.
- To prevent model errors caused by missing columns.

### 2. One-Hot Encoding

Used for categorical columns through:

```text
OneHotEncoder(handle_unknown="ignore", sparse_output=False)
```

Why it is used:

- ML models cannot directly understand text categories.
- One-hot encoding converts categories such as airline, airport, delay reason, and weather into numeric columns.
- `handle_unknown="ignore"` prevents failure when a new category appears during inference.

### 3. Standard Scaling

Used through:

```text
StandardScaler()
```

Why it is used:

- Neural networks and linear models perform better when numeric values are on similar scales.
- Features like `distance_km`, `ticket_price`, and `delay_minutes` have very different ranges.

### 4. Min-Max Scaling for Amount Head

Used in:

```text
models/dual_headed_dnn.py
MinMaxScaler()
```

Why it is used:

- The DNN predicts both eligibility and compensation amount.
- Compensation amount can be much larger than eligibility values.
- Scaling the amount target stabilizes neural network learning.

## Models Used in the Project

## 1. Dual-Headed DNN

Source:

```text
models/dual_headed_dnn.py
```

Model type:

```text
MLPRegressor wrapped as DualHeadedDNNRegressor
```

### Why It Is Used

The Dual-Headed DNN is used as a deep-learning candidate model. It learns shared patterns from flight disruption features and produces two outputs:

- eligibility probability
- compensation amount

This is useful because eligibility and amount are related problems. For example, a long delay may increase both the probability of eligibility and the estimated compensation amount.

### Deep Learning Concepts Used

| Concept | Use in Project |
|---|---|
| Multilayer Perceptron | Learns nonlinear patterns from tabular flight data. |
| Shared hidden layers | Same learned representation is used for both outputs. |
| Dual output heads | One output represents eligibility, another represents amount. |
| ReLU activation | Adds nonlinearity and helps learn complex patterns. |
| Adam optimizer | Adaptive gradient-based optimizer for neural training. |
| L2 regularization | Reduces overfitting. |
| Early stopping | Stops training when validation performance stops improving. |
| Validation split | Holds back part of training data for neural validation. |
| Target scaling | Scales compensation amount to make training stable. |

### Parameters Used

```text
hidden_layer_sizes = (96, 48, 24)
activation = "relu"
solver = "adam"
alpha = 0.001
learning_rate_init = 0.001
max_iter = 140
early_stopping = True
validation_fraction = 0.12
n_iter_no_change = 10
random_state = 42
amount_scaler = MinMaxScaler()
```

### Output Handling

```text
Output 0 -> eligibility probability
Output 1 -> compensation amount
```

The eligibility output is clipped between:

```text
0.001 and 0.999
```

The amount output is inverse-transformed back to INR using `MinMaxScaler`.

## 2. Random Forest

Used as:

```text
RandomForestClassifier
RandomForestRegressor
```

### Why It Is Used

Random Forest is used because it works well on tabular data and handles nonlinear relationships between features. It also reduces overfitting by combining many decision trees.

### Parameters Used

Classifier:

```text
n_estimators = 180
min_samples_leaf = 8
class_weight = "balanced"
n_jobs = -1
random_state = 42
```

Regressor:

```text
n_estimators = 180
min_samples_leaf = 6
n_jobs = -1
random_state = 42
```

### Purpose

```text
Classifier -> compensation eligibility
Regressor  -> compensation amount
```

## 3. Gradient Boosting

Used as:

```text
GradientBoostingClassifier
GradientBoostingRegressor
```

### Why It Is Used

Gradient Boosting is used because it builds trees sequentially, where each new tree tries to correct the mistakes of previous trees. This is useful for complex compensation patterns.

### Parameters Used

Classifier:

```text
n_estimators = 160
learning_rate = 0.055
max_depth = 3
random_state = 42
```

Regressor:

```text
n_estimators = 160
learning_rate = 0.055
max_depth = 3
random_state = 42
```

### Purpose

```text
Classifier -> compensation eligibility
Regressor  -> compensation amount
```

## 4. Logistic Regression and Ridge Regression

Used as:

```text
LogisticRegression
Ridge
```

### Why They Are Used

These are baseline models. They help compare whether complex models are actually improving performance.

Logistic Regression is used for eligibility classification. Ridge Regression is used for compensation amount prediction.

### Parameters Used

Logistic Regression:

```text
max_iter = 2000
class_weight = "balanced"
n_jobs = 1
random_state = 42
```

Ridge Regression:

```text
alpha = 1.0
random_state = 42
```

## 5. Stacking Ensemble

Current selected production model:

```text
model_used = "StackingEnsemble"
model_type = "StackingClassifier"
```

### Why It Is Used

Stacking is used because different models learn different patterns. Random Forest may capture stable tree-based patterns, Gradient Boosting may capture sequential correction patterns, and Logistic/Ridge models provide simpler baseline signals. Stacking combines these predictions using a final estimator.

The currently saved artifact uses the Stacking Ensemble as the active model.

### Classification Stack Parameters

Base estimators:

```text
RandomForestClassifier(
  n_estimators = 120,
  min_samples_leaf = 10,
  class_weight = "balanced",
  n_jobs = -1,
  random_state = 42
)

GradientBoostingClassifier(
  n_estimators = 140,
  learning_rate = 0.055,
  max_depth = 3,
  random_state = 42
)

LogisticRegression(
  max_iter = 2000,
  class_weight = "balanced",
  n_jobs = 1
)
```

Final estimator:

```text
LogisticRegression(
  max_iter = 1000,
  class_weight = "balanced",
  n_jobs = 1
)
```

Stacking parameter:

```text
cv = 3
```

### Regression Stack Parameters

Base estimators:

```text
RandomForestRegressor(
  n_estimators = 120,
  min_samples_leaf = 8,
  n_jobs = -1,
  random_state = 42
)

GradientBoostingRegressor(
  n_estimators = 140,
  learning_rate = 0.055,
  max_depth = 3,
  random_state = 42
)

Ridge(
  alpha = 1.0,
  random_state = 42
)
```

Final estimator:

```text
Ridge(
  alpha = 0.5,
  random_state = 42
)
```

Stacking parameter:

```text
cv = 3
```

## 6. Category Model

Used as:

```text
GradientBoostingClassifier
```

### Why It Is Used

The main classifier predicts whether the user is eligible. The regressor predicts the amount. The category model separately predicts a readable compensation range category.

Example categories:

```text
none
low
medium
high
```

### Parameters Used

```text
n_estimators = 140
learning_rate = 0.055
max_depth = 3
random_state = 42
```

## 7. Optional XGBoost

Used only if the `xgboost` package is installed.

### Why It Is Supported

XGBoost is a powerful gradient boosting library commonly used for structured/tabular ML problems.

### Parameters Used

Classifier:

```text
n_estimators = 240
max_depth = 4
learning_rate = 0.045
subsample = 0.9
colsample_bytree = 0.9
eval_metric = "logloss"
random_state = 42
```

Regressor:

```text
n_estimators = 240
max_depth = 4
learning_rate = 0.045
subsample = 0.9
colsample_bytree = 0.9
random_state = 42
```

Current status:

```text
Skipped in current artifact because xgboost was not installed.
```

## 8. Optional CatBoost

Used only if the `catboost` package is installed.

### Why It Is Supported

CatBoost is strong for categorical and tabular data. It is included as an optional advanced candidate model.

### Parameters Used

Classifier:

```text
iterations = 300
depth = 5
learning_rate = 0.045
loss_function = "Logloss"
verbose = False
random_seed = 42
```

Regressor:

```text
iterations = 300
depth = 5
learning_rate = 0.045
loss_function = "RMSE"
verbose = False
random_seed = 42
```

Current status:

```text
Skipped in current artifact because catboost was not installed.
```

## 9. Optional LightGBM

Used only if the `lightgbm` package is installed.

### Why It Is Supported

LightGBM is a fast boosting model suitable for large tabular datasets. It is useful when training speed matters.

### Parameters Used

Classifier:

```text
n_estimators = 260
max_depth = -1
learning_rate = 0.045
subsample = 0.9
colsample_bytree = 0.9
class_weight = "balanced"
random_state = 42
verbose = -1
```

Regressor:

```text
n_estimators = 260
learning_rate = 0.045
subsample = 0.9
colsample_bytree = 0.9
random_state = 42
verbose = -1
```

Current status:

```text
Skipped in current artifact because lightgbm was not installed.
```

## Training and Evaluation Concepts

### Train-Validation Split

The dataset is split using:

```text
test_size = 0.2
stratify = y
random_state = 42
```

Why it is used:

- 80 percent of data is used for training.
- 20 percent is used for validation.
- Stratification keeps class distribution balanced between train and validation sets.

### Cross Validation

Used for candidate models:

```text
StratifiedKFold(
  n_splits = 3,
  shuffle = True,
  random_state = 42
)
```

Why it is used:

- Gives a more reliable estimate of model performance.
- Reduces dependency on one train/validation split.
- Preserves classification class balance in each fold.

### Evaluation Metrics

The project tracks:

```text
accuracy
precision
recall
F1 score
ROC AUC
regression amount error
feature importance
confusion matrix
```

Current saved model metrics:

```text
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
```

## Explainability Concepts

The project explains model predictions using:

```text
SHAP
Perturbation-based fallback
Permutation importance
```

### SHAP

SHAP is attempted for supported tree models:

```text
GradientBoostingClassifier
RandomForestClassifier
```

Why it is used:

- It helps explain which features pushed the prediction higher or lower.
- It makes the ML output easier to understand for users.

### Perturbation Fallback

If SHAP is not available or unsupported, the system changes important input features one by one and observes how the eligibility probability changes.

Why it is used:

- It provides explainability even when SHAP cannot be applied.
- It returns top contributing factors in a simple format.

## Final Prediction Response

The backend returns:

```text
eligibility
eligibility_probability
compensation_amount_inr
compensation_range_category
raw_model_amount_inr
confidence
top_factors
feature_contributions
model_used
model_type
prediction_trace_id
feature_vector
prediction_probabilities
entitlements
dgca_clause
reasoning
disclaimer
```

## Production Model Artifact

The trained model bundle is stored at:

```text
models/artifacts/compensation_model.pkl
```

It contains:

```text
classifier
regressor
category_model
metrics
```

The training metrics are stored at:

```text
models/artifacts/training_metrics.json
```

## Why Multiple Models Are Used

Multiple models are used because this project solves more than one ML problem:

```text
Classification:
  Predict whether compensation is likely.

Regression:
  Predict estimated compensation amount.

Category classification:
  Predict readable compensation range.

Explainability:
  Identify the most important factors.
```

Different algorithms are compared so the project can select the best candidate instead of relying on one fixed model.

## Final Summary

The user enters flight disruption details from the React frontend. The FastAPI backend validates and normalizes the input, then sends it to the trained ML inference layer. The current production model is a `StackingEnsemble`, supported by a regressor and category model. The training pipeline also includes a Dual-Headed DNN, Random Forest, Gradient Boosting, Logistic/Ridge baselines, and optional XGBoost, CatBoost, and LightGBM candidates. Deep-learning concepts used include MLP layers, shared representation learning, dual outputs, ReLU activation, Adam optimization, L2 regularization, target scaling, validation split, and early stopping.
