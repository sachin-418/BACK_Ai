# 🤖 AI Healthcare Assistant

> **A production-style AI Healthcare Assistant** built for final-year AI/ML projects and ML engineer interviews.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-green)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18%2B-61DAFB)](https://react.dev)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0%2B-3178C6)](https://typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 🎯 What This Project Does

The AI Healthcare Assistant is a **multi-modal medical assessment system** that allows users to:

1. **📝 Describe symptoms via text** — Natural language processing extracts symptoms, detects negation, and predicts possible conditions
2. **🎙️ Speak symptoms naturally** — Speech-to-text (faster-whisper) converts voice to text, then runs the same NLP pipeline
3. **📸 Upload skin images** — Computer vision (EfficientNet) classifies skin lesions and conditions
4. **❓ Answer follow-up questions** — Doctor-style question engine narrows down differential diagnosis
5. **📄 Download a PDF report** — Professional preliminary health report with predictions, explanations, and safety warnings

**⚠️ Medical Safety Disclaimer:** This system provides **AI-assisted preliminary assessments only**. It never claims to diagnose. All users are directed to consult qualified healthcare professionals.

---

## 🏗️ Architecture

```mermaid
graph TB
    subgraph Frontend["🖥️ React + Vite + TypeScript + Tailwind"]
        A[Landing Page]
        B[Text Assessment]
        C[Voice Assessment]
        D[Image Analysis]
        E[Report Download]
    end

    subgraph Backend["⚡ FastAPI + PostgreSQL"]
        F[API Routes]
        G[Inference Engine]
        H[Speech Service]
        I[Image Service]
        J[Report Service]
    end

    subgraph ML["🧠 ML Pipeline"]
        K[BioClinicalBERT NER]
        L[XGBoost Predictor]
        M[Question Engine]
        N[EfficientNet-B0]
        O[SHAP / Grad-CAM]
    end

    A --> F
    B --> F
    C --> H --> F
    D --> I --> N
    F --> G
    G --> K --> L --> M --> O
    G --> E
    N --> O --> E
```

---

## 📊 Datasets

See [`docs/DATASETS.md`](docs/DATASETS.md) for complete dataset documentation.

| Task | Primary Dataset | Size | Classes |
|------|--------------|------|---------|
| Symptom → Disease | Kaggle (132 symptoms × 42 diseases) | 4,920 | 42 |
| Medical NLP | GretelAI + MedDialog + Columbia KB | 1,065+ | 22-150 |
| Skin Lesion | HAM10000 + PAD-UFES-20 | 12,313 | 7 |
| Speech | faster-whisper (pre-trained) | — | — |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional)
- PostgreSQL 15 (or use SQLite for dev)

### 1. Clone & Setup

```bash
git clone <repo-url>
cd AI-Healthcare-Assistant
cp .env.example .env
# Edit .env with your credentials
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run database migrations (if using PostgreSQL)
# alembic upgrade head

# Start server
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. Docker (Recommended for Production)

```bash
docker-compose up --build
```

---

## 📁 Project Structure

```
AI-Healthcare-Assistant/
├── frontend/          # React + Vite + TypeScript + Tailwind
├── backend/           # FastAPI application
│   ├── api/routes/    # REST API endpoints
│   ├── inference/     # ML inference engine (NO training here)
│   └── services/      # Business logic layer
├── ml/                # ALL training code (separate from backend)
│   ├── text/          # Symptom extraction & disease prediction training
│   └── vision/        # Image classification training
├── data/              # Raw & processed datasets (gitignored)
├── artifacts/         # Trained model artifacts (gitignored)
├── notebooks/         # EDA & experimentation
├── docs/              # Architecture, datasets, deployment guides
├── docker/            # Dockerfiles
└── tests/             # Test suite
```

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test module
pytest tests/test_negation.py -v
pytest tests/test_emergency.py -v
pytest tests/test_api.py -v
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System design & component diagrams |
| [`docs/DATASETS.md`](docs/DATASETS.md) | Dataset sources, licenses, preparation |
| [`docs/MODEL_CARD.md`](docs/MODEL_CARD.md) | Model cards for each trained model |
| [`docs/API.md`](docs/API.md) | API reference & OpenAPI spec |
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | Docker & cloud deployment guide |
| [`docs/SAFETY.md`](docs/SAFETY.md) | Medical safety guidelines & disclaimers |

---

## 🛡️ Medical Safety

This system implements multiple safety layers:

1. **Emergency Detection** — Rule-based screening for life-threatening symptoms (chest pain, stroke signs, severe bleeding) before any prediction
2. **Negation Handling** — "I have fever but **no** cough" correctly encodes cough as absent
3. **Confidence Calibration** — Probabilities are calibrated; low-confidence predictions are flagged
4. **Explainability** — SHAP values show which symptoms drove each prediction
5. **Clear Disclaimers** — Every output includes: *"This is an AI-assisted preliminary assessment. Consult a healthcare professional."*

See [`docs/SAFETY.md`](docs/SAFETY.md) for complete safety protocol.

---

## 🏆 Why This Project Stands Out

| Skill Demonstrated | Implementation |
|-------------------|----------------|
| **NLP** | BioClinicalBERT NER, negation detection, symptom normalization |
| **Traditional ML** | XGBoost, LightGBM, Logistic Regression with hyperparameter tuning |
| **Deep Learning** | EfficientNet-B0 transfer learning for skin lesion classification |
| **Speech AI** | faster-whisper for real-time speech-to-text |
| **Computer Vision** | CNN baseline + EfficientNet with Grad-CAM explainability |
| **Explainable AI** | SHAP for text, Grad-CAM for images |
| **MLOps** | Docker, model artifacts, experiment tracking, reproducibility |
| **Backend Engineering** | FastAPI, PostgreSQL, Pydantic, async handlers |
| **Frontend Engineering** | React 18, TypeScript, Tailwind, responsive design |
| **Clinical Reasoning** | Differential diagnosis, follow-up questions, emergency triage |
| **Responsible AI** | Safety disclaimers, fairness considerations, bias mitigation |

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

**Dataset Licenses:** Individual datasets have their own licenses (CC BY, CC BY-NC-SA, Apache 2.0, etc.). See [`docs/DATASETS.md`](docs/DATASETS.md) for details.

---

## 🙏 Acknowledgments

- Kaggle community for the symptom-disease dataset
- ISIC Archive for HAM10000 and PAD-UFES-20
- Columbia DBMI for the Disease-Symptom Knowledge Base
- UCSD for MedDialog dataset
- MIT for faster-whisper
- Hugging Face for Transformers & BioClinicalBERT

---

> **Built with ❤️ for AI/ML engineering excellence.**
