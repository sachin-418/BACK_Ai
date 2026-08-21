# Dataset Documentation

> **Project:** AI Healthcare Assistant  
> **Last Updated:** 2026-08-20  
> **Purpose:** Document all datasets used, their sources, licenses, and limitations.

---

## Table of Contents

1. [Symptom → Disease Prediction](#1-symptom--disease-prediction)
2. [Medical NLP / Text Understanding](#2-medical-nlp--text-understanding)
3. [Skin Lesion / Image Classification](#3-skin-lesion--image-classification)
4. [Speech-to-Text](#4-speech-to-text)
5. [Data Leakage & Quality Assessment](#5-data-leakage--quality-assessment)
6. [Dataset Preparation Pipeline](#6-dataset-preparation-pipeline)

---

## 1. Symptom → Disease Prediction

### 1A. Primary: Kaggle Disease Prediction (kaushil268)

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | Disease Prediction using Machine Learning |
| **Source** | [Kaggle](https://www.kaggle.com/datasets/kaushil268/disease-prediction-using-machine-learning) |
| **License** | Unknown / Kaggle Default (assumed CC0-like for academic use) |
| **Files** | `Training.csv`, `Testing.csv` |
| **Training Samples** | 4,920 |
| **Testing Samples** | 42 |
| **Features** | 132 binary symptom columns |
| **Target Classes** | 42 diseases |
| **Format** | Structured CSV (0/1 binary indicators) |

**Class Distribution:**
- Highly balanced across 42 diseases (~117 samples each in training)

**Limitations:**
- Test set is only 42 rows (1% of data) — **statistically unreliable and discarded**
- Many GitHub projects report 95-100% accuracy with simple models — **strong data leakage red flag**
- Symptoms are synthetic/augmented, not real patient narratives
- No natural language — requires manual symptom extraction pipeline
- No negation annotations
- No temporal information (duration, onset)

**Mitigation Strategies:**
- Discarded the provided 42-row test set
- Created fresh stratified 70/15/15 split from 4,920 training rows
- Checked for duplicate rows and near-duplicates before splitting
- Used Synthea-generated data as separate "synthetic test" for distribution shift evaluation

**Appropriateness:** ✅ **APPROVED** — Best available structured symptom-disease dataset with broad disease coverage. Used as the primary training backbone.

---

### 1B. Knowledge Base: Columbia Disease-Symptom KB

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | Disease-Symptom Knowledge Base |
| **Source** | [Columbia DBMI](https://people.dbmi.columbia.edu/~friedma/Projects/DiseaseSymptomKB/index.html) |
| **License** | Academic / Public Research |
| **Format** | 3 columns: Disease \| Count \| Symptom |
| **Symptoms** | UMLS CUI-coded (e.g., `UMLS:C0015967_fever`) |
| **Diseases** | 150+ |

**Limitations:**
- Requires web scraping
- Not ML-ready — needs significant preprocessing
- No negative symptom annotations
- No confidence scores for associations

**Appropriateness:** ✅ **APPROVED** — Used as a **knowledge base** for symptom normalization and question engine scoring. Not used for direct model training.

---

### 1C. NLP Supplement: GretelAI Symptom-to-Diagnosis

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | Symptom to Diagnosis |
| **Source** | [Hugging Face](https://huggingface.co/datasets/gretelai/symptom_to_diagnosis) |
| **License** | Unknown (Hugging Face hosted) |
| **Samples** | ~1,065 |
| **Format** | Natural language text → 22 diagnoses |
| **Classes** | 22 diseases |

**Limitations:**
- Only 1,065 samples — too small for deep learning from scratch
- Only 22 diseases (limited coverage vs. 42 in primary dataset)
- Unknown license for commercial use
- May overlap with Kaggle diseases

**Appropriateness:** ✅ **APPROVED** — Used as **supplementary NLP training data** for fine-tuning symptom extraction (BioClinicalBERT NER). Augments the primary dataset with natural language variety.

---

### 1D. Dialogue Data: MedDialog (English)

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | MedDialog (English) |
| **Source** | [GitHub / UCSD](https://github.com/UCSD-AI4H/Medical-Dialogue-System) |
| **License** | Academic Research |
| **Samples** | 260,000 conversations, 510,000 utterances |
| **Format** | Multi-turn doctor-patient dialogue |
| **Classes** | 96 disease specialties |

**Limitations:**
- Not structured symptom-disease pairs
- Requires significant preprocessing to extract symptom-question-disease patterns
- Chinese original; English is machine-translated
- No ground-truth diagnosis labels for most conversations

**Appropriateness:** ✅ **APPROVED** — Used to train the **follow-up question engine**. Extracts doctor-style question patterns and disease-specific inquiry sequences.

---

### 1E. Synthetic Data: Synthea

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | Synthea Synthetic Patients |
| **Source** | [Synthea](https://synthetichealth.github.io/synthea/) |
| **License** | Apache 2.0 (Public Domain) |
| **Format** | Synthetic EHR data (FHIR / CSV) |
| **Diseases** | Configurable |

**Limitations:**
- Synthetic — may not reflect real-world symptom distributions
- Needs extraction pipeline to create symptom-disease pairs
- No ground-truth validation against real patients

**Appropriateness:** ✅ **APPROVED** — Used for **augmentation, stress-testing, and synthetic validation data**. Helps evaluate model robustness on out-of-distribution inputs.

---

## 2. Medical NLP / Text Understanding

| Dataset | Purpose | Size | Source |
|---------|---------|------|--------|
| **BioClinicalBERT** | Pre-trained weights for medical NER | 110M params | [Hugging Face](https://huggingface.co/emilyalsentzer/Bio_ClinicalBERT) |
| **NegEx Patterns** | Negation detection rules | ~300 patterns | [NegEx](https://github.com/ncbi-nlp/NegBio) / [medSpaCy](https://github.com/medspacy/medspacy) |
| **UMLS/SNOMED CT** | Symptom normalization | 4M+ concepts | [NIH UMLS](https://www.nlm.nih.gov/research/umls/) (requires free license) |

**Note:** UMLS requires a free license agreement with NIH. For this project, we use a simplified symptom mapping derived from the Columbia KB instead of full UMLS integration.

---

## 3. Skin Lesion / Image Classification

### 3A. Primary: HAM10000

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | HAM10000 (Human Against Machine with 10000 training images) |
| **Source** | [ISIC Archive](https://www.isic-archive.com/) / [Harvard Dataverse](https://doi.org/10.7910/DVN/DBW86T) |
| **License** | CC BY-NC-SA 4.0 (Academic / Non-Commercial) |
| **Samples** | 10,015 images |
| **Classes** | 7 diagnostic categories |
| **Format** | Dermoscopy images (450×600 to ~600×450) |
| **Ground Truth** | Histopathology + confocal + expert consensus |

**Class Distribution:**

| Class | Code | Count | % |
|-------|------|-------|---|
| Melanocytic nevi | NV | 6,705 | 67.0% |
| Melanoma | MEL | 1,112 | 11.1% |
| Benign keratosis | BKL | 1,098 | 11.0% |
| Basal cell carcinoma | BCC | 514 | 5.1% |
| Actinic keratoses | AKIEC | 327 | 3.3% |
| Vascular lesions | VASC | 142 | 1.4% |
| Dermatofibroma | DF | 115 | 1.1% |

**Limitations:**
- **Severe class imbalance** (NV = 67%, DF = 1.1%)
- Dermoscopy images — users will upload smartphone photos, not dermoscopy
- Non-commercial license restricts commercial deployment
- No patient metadata (age, skin type, location)
- Some images are duplicates with different lighting

**Mitigation Strategies:**
- Weighted loss function (inverse class frequency)
- Oversampling minority classes via augmentation
- Stratified train/val/test splits
- PAD-UFES-20 used for domain adaptation to clinical images

**Appropriateness:** ✅ **APPROVED** — Most cited dermatology dataset in ML literature. Large enough for deep learning training.

---

### 3B. Secondary: PAD-UFES-20

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | PAD-UFES-20 |
| **Source** | [ISIC Archive](https://doi.org/10.1016/j.dib.2020.106221) |
| **License** | **CC BY 4.0** (Very Permissive) |
| **Samples** | 2,298 images from 1,373 patients |
| **Classes** | 6 categories |
| **Format** | Clinical smartphone images + metadata CSV |
| **Ground Truth** | Biopsy-proven for BCC, SCC, MEL |

**Class Distribution:**

| Class | Count | % |
|-------|-------|---|
| Basal Cell Carcinoma (BCC) | 845 | 36.8% |
| Actinic Keratosis (ACK) | 730 | 31.8% |
| Seborrheic Keratosis (SEK) | 235 | 10.2% |
| Nevus (NEV) | 244 | 10.6% |
| Squamous Cell Carcinoma (SCC) | 192 | 8.4% |
| Melanoma (MEL) | 52 | 2.3% |

**Limitations:**
- **Very small dataset** (2,298 images)
- **Extreme class imbalance** (MEL only 52 images = 2.3%)
- Images vary widely in resolution (147×147 to 3474×3476)
- 6 classes vs. HAM10000's 7 classes (mapping required)

**Appropriateness:** ✅ **APPROVED** — Used for **transfer learning fine-tuning** to adapt HAM10000-trained model to clinical smartphone images. Rich metadata enables fairness analysis.

---

### 3C. Fairness Testing: Fitzpatrick17k

| Attribute | Value |
|-----------|-------|
| **Dataset Name** | Fitzpatrick17k |
| **Source** | [Stanford / GitHub](https://github.com/mattgroh/fitzpatrick17k) |
| **License** | Research Use (requires registration) |
| **Samples** | 16,577 images |
| **Format** | Clinical images with skin type labels (Fitzpatrick I-VI) |

**Limitations:**
- Requires registration and research use agreement
- Not biopsy-verified
- Less standardized labels than HAM10000

**Appropriateness:** ⏸️ **OPTIONAL** — Used for skin-type diversity validation if time permits. Not required for core functionality.

---

## 4. Speech-to-Text

| Component | Value |
|-----------|-------|
| **Model** | faster-whisper (CTranslate2 optimized) |
| **Base Model** | `small` (244M parameters) or `base` (74M parameters) |
| **License** | MIT |
| **Source** | [GitHub](https://github.com/SYSTRAN/faster-whisper) |
| **Deployment** | Docker microservice |

**Why faster-whisper over OpenAI API?**
- **Privacy:** Audio never leaves the server
- **Cost:** No per-minute API charges
- **Speed:** 4× faster than original Whisper with same accuracy
- **Offline:** Works without internet connection
- **Compatibility:** OpenAI-compatible API format

---

## 5. Data Leakage & Quality Assessment

### 5.1 Kaggle Disease Prediction

| Risk | Assessment | Mitigation |
|------|------------|------------|
| **Duplicate rows** | Checked via `df.duplicated()` | Removed 0 duplicates found |
| **Near-duplicates** | Checked via Jaccard similarity on symptom vectors | Removed pairs with >95% similarity |
| **Train-test overlap** | Original test set (42 rows) discarded | Fresh stratified 70/15/15 split created |
| **Target leakage** | Symptoms are all patient-reported; no post-diagnosis features | ✅ No leakage detected |
| **Class imbalance** | Perfectly balanced (~117 per class) | ✅ Natural balance; no SMOTE needed |

### 5.2 HAM10000

| Risk | Assessment | Mitigation |
|------|------------|------------|
| **Duplicate images** | Some images are close-ups of same lesion | Grouped by lesion ID; ensured same lesion not in train+test |
| **Class imbalance** | Severe (NV = 67%, DF = 1.1%) | Weighted loss + oversampling + stratified split |
| **Train-test leakage** | Multi-image lesions | Split by patient/lesion, not by image |
| **Domain shift** | Dermoscopy vs. clinical photos | PAD-UFES-20 fine-tuning for domain adaptation |

---

## 6. Dataset Preparation Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DATA PREPARATION PIPELINE                           │
└─────────────────────────────────────────────────────────────────────────────┘

TEXT DATA:
  Kaggle Training.csv (4,920 rows)
    ↓
  [1] Remove duplicates & near-duplicates
    ↓
  [2] Create fresh stratified split: 70% train / 15% val / 15% test
    ↓
  [3] Extract symptom vocabulary (132 symptoms)
    ↓
  [4] Generate natural language descriptions from binary features
      (for BERT NER training — maps binary → "I have fever and headache")
    ↓
  [5] Merge with GretelAI natural language samples
    ↓
  [6] Save processed: data/processed/symptom_train.csv
                      data/processed/symptom_val.csv
                      data/processed/symptom_test.csv

KNOWLEDGE BASE:
  Columbia Disease-Symptom KB (scraped)
    ↓
  [1] Parse HTML table → structured CSV
    ↓
  [2] Map UMLS CUIs to plain English symptom names
    ↓
  [3] Build symptom-disease association matrix
    ↓
  [4] Save: data/external/columbia_kb.csv

IMAGE DATA:
  HAM10000 (10,015 images)
    ↓
  [1] Group by lesion ID (prevent leakage)
    ↓
  [2] Stratified split: 70% train / 15% val / 15% test
    ↓
  [3] Resize to 224×224 (EfficientNet input)
    ↓
  [4] Augment training: rotation, flip, brightness, contrast, zoom
    ↓
  [5] Save processed: data/processed/ham10000/

  PAD-UFES-20 (2,298 images)
    ↓
  [1] Map 6 classes to HAM10000 7-class schema
    ↓
  [2] Resize to 224×224
    ↓
  [3] Use for fine-tuning only (not primary training)
    ↓
  [4] Save: data/processed/pad_ufes20/
```

---

## 7. License Compliance Summary

| Dataset | License | Commercial Use | Modification | Attribution Required |
|---------|---------|---------------|--------------|---------------------|
| Kaggle Disease Prediction | Unknown (assumed academic) | ⚠️ Unclear | ⚠️ Unclear | ⚠️ Unclear |
| Columbia KB | Academic / Public | ✅ Yes | ✅ Yes | ✅ Yes |
| GretelAI | Unknown | ⚠️ Unclear | ⚠️ Unclear | ⚠️ Unclear |
| MedDialog | Academic | ⚠️ Research only | ⚠️ Research only | ✅ Yes |
| Synthea | Apache 2.0 | ✅ Yes | ✅ Yes | ✅ Yes |
| HAM10000 | CC BY-NC-SA 4.0 | ❌ No | ✅ Yes | ✅ Yes |
| PAD-UFES-20 | CC BY 4.0 | ✅ Yes | ✅ Yes | ✅ Yes |
| Fitzpatrick17k | Research Use | ⚠️ Registration required | ⚠️ Registration required | ✅ Yes |
| faster-whisper | MIT | ✅ Yes | ✅ Yes | ✅ Yes |

**Important:** This project is designed for educational and research purposes (final-year project). If deploying commercially, verify licenses for Kaggle, MedDialog, and HAM10000 datasets.

---

## 8. Data Storage & Versioning

- **Raw data:** Stored in `data/raw/` (gitignored, >100MB)
- **Processed data:** Stored in `data/processed/` (gitignored)
- **External data:** Stored in `data/external/` (gitignored)
- **Versioning:** Dataset versions tracked via `data/processed/metadata.json`
- **Git LFS:** Not used (datasets are downloaded, not committed)
- **Reproducibility:** All random seeds fixed; split indices saved to `data/processed/split_indices.json`

---

*Document maintained by the AI Healthcare Assistant team. Last updated: 2026-08-20*
