# System Architecture

> **Project:** AI Healthcare Assistant  
> **Last Updated:** 2026-08-20

---

## Overview

The AI Healthcare Assistant is a **modular, cloud-deployable** multi-modal medical assessment system.

---

## High-Level Architecture

```mermaid
flowchart TB
    subgraph Client["Client Browser"]
        FE[React + Vite + TypeScript + Tailwind]
    end

    subgraph APILayer["API Layer (FastAPI)"]
        R1[/assessment]
        R2[/voice]
        R3[/image]
        R4[/report]
        R5[/history]
    end

    subgraph Services["Services"]
        SS[SpeechService]
        IS[ImageService]
        RS[ReportService]
        STS[StorageService]
    end

    subgraph Inference["Inference Engine"]
        ED[EmergencyDetector]
        SE[SymptomExtractor]
        ND[NegationDetector]
        SN[SymptomNormalizer]
        PR[Predictor]
        QE[QuestionEngine]
        EX[Explainability]
        CF[Confidence]
        IC[ImageClassifier]
    end

    subgraph Artifacts["Model Artifacts"]
        TM[Text Model - XGBoost + SHAP]
        IM[Image Model - EfficientNet-B0]
        STT[STT Model - faster-whisper]
    end

    subgraph DB["PostgreSQL"]
        T1[(Sessions)]
        T2[(Symptoms)]
        T3[(Predictions)]
        T4[(Reports)]
    end

    FE --> R1 & R2 & R3 & R4 & R5
    R2 --> SS
    R3 --> IS
    R4 --> RS
    R1 & R5 --> STS
    SS --> SE
    IS --> IC
    R1 --> ED
    ED --> SE --> ND --> SN --> PR --> QE --> EX --> CF
    PR --> TM
    IC --> IM
    SS --> STT
    STS --> DB
    RS --> DB
```

---

## Component Breakdown

### 1. Frontend (frontend/)

| Page | Route | Purpose |
|------|-------|---------|
| Landing | / | Project overview, safety disclaimer |
| Assessment | /assessment | Text-based symptom input, follow-up questions |
| Voice | /voice | Voice recording, transcription, assessment |
| Image Analysis | /image-analysis | Skin image upload, classification, Grad-CAM |
| Report | /report | View and download generated PDF report |
| History | /history | Previous assessment sessions |
| About | /about | Project information, datasets, limitations |

**Key Design Principles:**
- Component-based architecture (reusable symptom chips, prediction cards)
- Responsive design (mobile-first with Tailwind)
- Type-safe API calls via Axios
- Real-time UI updates during follow-up questioning

---

### 2. Backend API (backend/api/routes/)

| Route | Method | Description |
|-------|--------|-------------|
| /api/v1/assessment | POST | Submit symptoms, get predictions |
| /api/v1/assessment/{id}/followup | POST | Submit follow-up answer, get updated prediction |
| /api/v1/voice | POST | Upload audio, get transcription + assessment |
| /api/v1/image | POST | Upload image, get classification |
| /api/v1/report/{id} | GET | Generate and download PDF report |
| /api/v1/history | GET | List previous assessments |
| /api/v1/health | GET | Health check |

**Design Principles:**
- Routes are thin - they validate input, call services, return responses
- No ML logic in routes
- Pydantic schemas for request/response validation
- Async handlers for I/O-bound operations

---

### 3. Inference Engine (backend/inference/)

The inference engine is the heart of the system. It receives structured inputs and returns structured outputs.

#### 3.1 Emergency Detector (emergency_detector.py)

**Purpose:** Screen for life-threatening symptoms before any prediction.

**Input:** Raw user text or extracted symptoms
**Output:** `{is_emergency: bool, emergency_type: str | None, message: str}`

**Logic:**
1. Keyword-based rule matching (chest pain, stroke signs, severe bleeding)
2. Severity scoring
3. If emergency detected: return immediate warning, skip prediction

**Why first?** Safety-critical. Never provide a disease prediction if emergency symptoms are present.

---

#### 3.2 Symptom Extractor (symptom_extractor.py)

**Purpose:** Extract canonical symptoms from free-text user input.

**Input:** "I have had a high fever for three days, severe headache, vomiting and pain behind my eyes."
**Output:** `{positive: [high_fever, headache, vomiting, pain_behind_eyes], negative: []}`

**Approach:**
- Fine-tuned BioClinicalBERT for Named Entity Recognition (NER)
- Trained on GretelAI natural language descriptions + synthetic augmentations
- Maps extracted entities to 132 canonical symptom names

**Why BioClinicalBERT?** Pre-trained on MIMIC-III clinical notes; understands medical terminology better than general BERT.

---

#### 3.3 Negation Detector (negation_detector.py)

**Purpose:** Identify negated symptoms (e.g., "no cough", "without fever").

**Input:** User text + extracted symptom spans
**Output:** `{negated_symptoms: [cough], affirmed_symptoms: [fever]}`

**Approach:**
- Rule-based: NegEx patterns ("no", "not", "without", "denies")
- ML-augmented: BERT token classification for complex negation

**Why critical?** Without negation detection, "no cough" becomes a positive cough feature, leading to dangerous misdirection.

---

#### 3.4 Symptom Normalizer (symptom_normalizer.py)

**Purpose:** Map varied user expressions to canonical symptom names.

**Examples:**
| User Input | Canonical Name |
|------------|---------------|
| high fever, running a temperature, feeling hot | high_fever |
| bad headache, splitting headache | headache |
| throwing up, puking | vomiting |

**Approach:**
- Dictionary-based mapping with fuzzy string matching
- Columbia Disease-Symptom KB as the authority
- UMLS CUI codes where available

---

#### 3.5 Predictor (predictor.py)

**Purpose:** Predict top-3 diseases from structured symptom vector.

**Input:** `{symptoms: [high_fever, headache], negative_symptoms: [cough]}`
**Output:** `{predictions: [{disease: Dengue, probability: 0.62, confidence: moderate}, ...]}`

**Model:** XGBoost (selected after comparison with LightGBM, Random Forest, Logistic Regression)

**Why XGBoost?**
- Best F1-score on stratified validation
- Native handling of class imbalance
- SHAP-compatible for explainability
- Fast inference (~5ms for 132 features)
- Small artifact size (~2MB)

**Calibration:** Isotonic regression applied to raw probabilities.

---

#### 3.6 Question Engine (question_engine.py)

**Purpose:** Generate intelligent follow-up questions to narrow differential diagnosis.

**Input:** Current symptoms, current predictions, question history
**Output:** `{next_question: "Do you experience shaking chills?", question_id: "q7", expected_information_gain: 0.34}`

**Scoring Formula:**
```
Question Score =
    diagnostic_discrimination * 0.4
  + emergency_priority * 0.3
  + symptom_relevance * 0.2
  + unanswered_information * 0.1
  - repetition_penalty * 0.5
```

**Knowledge Sources:**
- Columbia Disease-Symptom KB (symptom-disease associations)
- MedDialog (doctor question patterns)
- Current model probabilities (information gain)

**Stopping Conditions:**
1. Max confidence > 0.75 for top prediction
2. Max questions reached (default: 5)
3. No useful unanswered questions remain

---

#### 3.7 Explainability (explainability.py)

**Purpose:** Explain why the model made each prediction.

**Text (SHAP):**
- TreeSHAP values for each symptom per disease
- Shows directional contribution: +high_fever increases Dengue probability
- Global feature importance for model understanding

**Image (Grad-CAM):**
- Last convolutional layer attention maps
- Highlights regions of the image influencing prediction
- Overlay on original image for user visualization

---

#### 3.8 Confidence (confidence.py)

**Purpose:** Convert raw model scores into user-friendly confidence categories.

| Score Range | Category | UI Color | Action |
|-------------|----------|----------|--------|
| 0.00 - 0.20 | Very Low | Gray | Flag as unreliable |
| 0.20 - 0.40 | Low | Yellow | Suggest more symptoms |
| 0.40 - 0.60 | Moderate | Orange | Standard assessment |
| 0.60 - 0.80 | High | Light Green | Reliable prediction |
| 0.80 - 1.00 | Very High | Green | Strong suggestion |

---

### 4. Services (backend/services/)

| Service | Responsibility |
|---------|---------------|
| speech_service.py | Upload audio to faster-whisper microservice, return transcript |
| image_service.py | Preprocess image, run EfficientNet inference, return classification + Grad-CAM |
| report_service.py | Generate professional PDF report from assessment data |
| storage_service.py | CRUD operations for sessions, symptoms, predictions, reports |

---

### 5. ML Training (ml/)

**Critical Rule:** The ml/ directory is completely separate from backend/. It trains models and saves artifacts. The backend only loads artifacts.

| Module | Purpose |
|--------|---------|
| ml/text/prepare_dataset.py | Merge Kaggle + Columbia + GretelAI, create splits |
| ml/text/train_baseline.py | Logistic Regression, Random Forest |
| ml/text/train_xgboost.py | XGBoost with Optuna hyperparameter tuning |
| ml/text/train_lightgbm.py | LightGBM with Optuna |
| ml/text/train_bert_ner.py | Fine-tune BioClinicalBERT for symptom NER |
| ml/text/evaluate.py | Metrics, confusion matrix, calibration curves |
| ml/vision/prepare_dataset.py | HAM10000 + PAD-UFES-20 preprocessing |
| ml/vision/train_cnn_baseline.py | Custom CNN from scratch |
| ml/vision/train_efficientnet.py | Transfer learning EfficientNet-B0 |
| ml/vision/evaluate.py | Per-class metrics, Grad-CAM validation |
| ml/common/metrics.py | Shared metric computation (F1, AUC, etc.) |
| ml/common/reproducibility.py | Seed setting, deterministic operations |

---

### 6. Database Schema

```sql
-- Sessions table
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_at TIMESTAMP DEFAULT NOW(),
    session_type VARCHAR(20) CHECK (session_type IN ('text', 'voice', 'image')),
    status VARCHAR(20) DEFAULT 'in_progress'
);

-- Symptoms table
CREATE TABLE symptoms (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id),
    symptom_name VARCHAR(100),
    is_present BOOLEAN,
    extracted_from TEXT,
    confidence FLOAT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Predictions table
CREATE TABLE predictions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id),
    disease_name VARCHAR(100),
    probability FLOAT,
    confidence_category VARCHAR(20),
    rank INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Questions table
CREATE TABLE questions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id),
    question_text TEXT,
    answer TEXT,
    question_number INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Reports table
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id),
    report_path VARCHAR(255),
    generated_at TIMESTAMP DEFAULT NOW()
);
```

---

## Data Flow

### Text Assessment Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant A as /assessment API
    participant E as EmergencyDetector
    participant S as SymptomExtractor
    participant N as NegationDetector
    participant P as Predictor
    participant Q as QuestionEngine
    participant D as Database

    U->>F: "I have fever and headache but no cough"
    F->>A: POST /api/v1/assessment
    A->>E: Raw text
    E-->>A: {is_emergency: false}
    A->>S: Raw text
    S-->>A: {positive: [fever, headache], negative: [cough]}
    A->>N: Extracted symptoms + text
    N-->>A: {affirmed: [fever, headache], negated: [cough]}
    A->>P: Structured symptoms
    P-->>A: Top-3 predictions
    A->>Q: Current state
    Q-->>A: Next follow-up question
    A->>D: Save session, symptoms, predictions
    A-->>F: {predictions, question, emergency: null}
    F-->>U: Display predictions + ask follow-up
```

---

## Deployment Architecture

```mermaid
graph LR
    subgraph DockerCompose["Docker Compose"]
        subgraph FrontendContainer["Frontend Container"]
            Nginx[Nginx - Serves React SPA]
        end

        subgraph BackendContainer["Backend Container"]
            FastAPI[FastAPI App - Port 8000]
        end

        subgraph WhisperContainer["Whisper Container"]
            FW[faster-whisper - Port 8001]
        end

        subgraph DBContainer["Database Container"]
            PG[PostgreSQL 15 - Port 5432]
        end
    end

    User[User Browser] --> Nginx
    Nginx --> FastAPI
    FastAPI --> FW
    FastAPI --> PG
```

**Cloud Deployment:**
- Render: Easy Docker deploy with managed PostgreSQL
- Railway: Similar to Render, good free tier
- AWS: ECS/Fargate for containers, RDS for PostgreSQL
- Azure: Container Apps + Azure Database for PostgreSQL
- Google Cloud: Cloud Run + Cloud SQL

See docs/DEPLOYMENT.md for detailed instructions.

---

## Security and Privacy

1. No PII Storage: Sessions are anonymous
2. Encrypted at Rest: PostgreSQL with SSL
3. Input Validation: Pydantic schemas prevent injection
4. Rate Limiting: API endpoints rate-limited
5. CORS: Configured for specific frontend origins
6. Medical Data: All outputs include disclaimers

---

*Document maintained by the AI Healthcare Assistant team. Last updated: 2026-08-20*
