# Kestrel Home – AI-Powered Service Request Routing

An AI-powered service request classification system that analyses customer requests and recommends the appropriate service team. The application combines machine learning with a FastAPI backend and Streamlit frontend to support faster and more consistent customer service routing.

## Project Overview

Kestrel Home Service Routing predicts the appropriate service team based on customer request details, including the message, contact channel, product family, warranty status, and request source.

The system is designed to assist customer service employees by providing a routing recommendation along with supporting information.

### Key Features

- Automated classification of customer service requests.
- Seven service team categories.
- TF-IDF-based text feature extraction.
- Linear Support Vector Classifier (LinearSVC).
- FastAPI prediction endpoint.
- Interactive Streamlit web application.
- Supporting terms and prediction explanations.
- Decision-margin-based manual review recommendation.
- Input validation and API error handling.

## Service Teams

The model predicts one of the following seven teams:

1. Repairs
2. Billing
3. Filters & Consumables
4. Installs & Demo
5. Returns & Replacement
6. Warranty Claims
7. Product Advice

## Dataset

The project uses the Kestrel Home Service Routing assessment dataset.

The dataset contains historical customer service requests and their initial service team assignments.

| Dataset | Records |
|---|---:|
| Training dataset | 10,822 |
| Test dataset | 2,178 |
| Total | 13,000 |

The model uses the following input features:

- Customer request text
- Contact channel
- Product family
- Warranty status
- Request source

The target variable is the initial service team assignment (`team_label`).

**Data privacy:** Original assessment data and identifiable customer information are not included in this public repository.

## Exploratory Data Analysis

Exploratory Data Analysis was performed to understand:

- Dataset structure and data types.
- Missing values and duplicate records.
- Service team distribution.
- Contact channel distribution.
- Product family distribution.
- Warranty status distribution.
- Request source distribution.
- Customer request text length and word count.
- Relationships between input features and service team assignments.

## Data Preprocessing

The following preprocessing operations were performed:

- Standardisation of historical service team names.
- Text lowercasing and whitespace normalisation.
- Removal of known embedded automated-tool instruction text.
- Preparation of text and categorical features.
- Chronological train-validation splitting.

The preprocessing pipeline was designed to avoid using downstream resolution information that would cause data leakage.

## Model Development

### TF-IDF + LinearSVC

The final classification pipeline combines:

**TF-IDF Vectorizer**
- Extracts text features from customer requests.
- Uses unigrams and bigrams.
- Applies a maximum feature limit of 100,000.
- Uses sublinear term frequency scaling.

**One-Hot Encoding**
- Encodes categorical input features.
- Handles previously unseen categories.

**LinearSVC**
- Classifies customer requests into one of seven service teams.

## Model Evaluation

The model was evaluated using a chronological validation split.

| Evaluation Metric | Result |
|---|---:|
| Validation Accuracy | 95.10% |
| Macro F1-Score | 94.92% |
| Validation Records | 2,165 |
| Correct Predictions | 2,059 |
| Incorrect Predictions | 106 |
| Error Rate | 4.90% |

The evaluation indicates strong performance across the seven service categories. However, some ambiguous requests can still be assigned to an incorrect team.

## Prediction Output

The final model was trained using all 10,822 labelled training records and used to generate predictions for 2,178 unlabelled test records.

The output file is:

`predictions.csv`

It contains the predicted service team for each test request and follows the supplied sample submission format.

## Application Architecture

The application uses a frontend-backend architecture.

```text
Customer Request
       |
       v
Streamlit Web Interface
       |
       v
FastAPI Prediction Endpoint
       |
       v
Text and Categorical Preprocessing
       |
       v
TF-IDF + One-Hot Encoding
       |
       v
LinearSVC Classification
       |
       v
Predicted Service Team
       |
       v
Supporting Terms and Review Status
       |
       v
Streamlit Prediction Results
```

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Text Processing | TF-IDF |
| Classification | LinearSVC |
| Backend | FastAPI |
| API Server | Uvicorn |
| Frontend | Streamlit |
| Model Persistence | Joblib |
| Development | Jupyter Notebook, VS Code |

## Project Structure

```text
kestrel-home-service-routing/
│
├── app.py
├── main.py
├── routing_model.joblib
├── model_metadata.json
├── predictions.csv
├── requirements.txt
├── README.md
│
└── evidence/
    ├── screenshots/
    └── testing/
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd kestrel-home-service-routing
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual repository URL.

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the FastAPI Backend

Open a terminal and run:

```bash
uvicorn main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 5. Start the Streamlit Application

Open another terminal, activate the same virtual environment, and run:

```bash
streamlit run app.py
```

The application will open in your browser, usually at:

`http://localhost:8501`

Keep the FastAPI backend running while using the Streamlit application.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Health status |
| POST | `/predict` | Predicts the service team |

### Example Prediction Request

```json
{
  "request_text": "My washing machine is making a loud noise during operation.",
  "channel": "chat",
  "product_family": "Washing Machine",
  "warranty_status": "In Warranty",
  "source": "CRM"
}
```

### Prediction Response

The API returns:

- Predicted service team.
- Supporting request terms.
- Decision margin.
- Review status.
- Explanation note.

**Note:** The decision margin is an uncalibrated model score, not a probability. The manual review threshold is a heuristic.

## Testing

Testing was performed across the application and its components, including:

- Functional prediction testing.
- Service-team routing scenarios.
- Business-rule scenarios.
- Input validation.
- API endpoint testing.
- User interface testing.
- Error handling and reliability checks.

Testing also identified cases where the model could disagree with the expected service policy. These limitations should be considered before using the system in a production environment.

## Limitations

- Predictions depend on the quality and clarity of customer request descriptions.
- Similar requests may belong to different service teams depending on context.
- Model predictions are not guaranteed to match every business rule.
- Decision margins are not calibrated confidence probabilities.
- The manual review threshold is heuristic and requires further validation.
- The application is a prototype and has not been integrated with a live customer service platform.

Human review is recommended for ambiguous requests and potentially incorrect routing decisions.

## Future Enhancements

- Improve routing of ambiguous customer requests.
- Add policy-based validation and routing checks.
- Calibrate prediction confidence and manual review thresholds.
- Expand testing with additional real-world scenarios.
- Integrate with customer service management platforms.
- Monitor routing performance and model drift.

## Business Objective

The project aims to improve customer service assignment consistency, reduce avoidable routing transfers, and support faster handling of customer requests.

The model provides an initial routing recommendation, while service employees retain responsibility for verifying the assignment.

## Author

Developed as part of the AI Engineer / Applied AI assessment for Kestrel Home.

**Project:** AI-Powered Service Request Routing  
**Model:** TF-IDF + LinearSVC  
**Backend:** FastAPI  
**Frontend:** Streamlit  
**Validation Accuracy:** 95.10%
