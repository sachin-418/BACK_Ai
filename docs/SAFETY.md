# Medical Safety Guidelines

> **Project:** AI Healthcare Assistant  
> **Last Updated:** 2026-08-20  
> **Classification:** CRITICAL — Read before deployment

---

## 1. Core Safety Principle

**This system is an AI-assisted preliminary assessment tool. It NEVER provides definitive medical diagnoses.**

Every user interaction must include a clear disclaimer:

> "This is an AI-assisted preliminary assessment based on the symptoms you provided. It is NOT a medical diagnosis. Please consult a qualified healthcare professional for accurate diagnosis and treatment."

---

## 2. Emergency Detection Protocol

### 2.1 Purpose

Emergency detection runs **BEFORE** any disease prediction. If emergency symptoms are detected, the system must:

1. **Immediately halt** the prediction pipeline
2. **Display a prominent emergency warning** in the UI
3. **Recommend calling emergency services** (911, 112, local emergency number)
4. **NOT provide any disease prediction** that could delay care
5. **Log the emergency flag** for audit purposes

### 2.2 Emergency Symptom Categories

| Category | Keywords / Patterns | Severity |
|----------|---------------------|----------|
| Cardiac | "chest pain", "chest pressure", "chest tightness", "pain radiating to arm", "pain radiating to jaw" | CRITICAL |
| Stroke | "sudden weakness", "one-sided weakness", "facial droop", "slurred speech", "sudden confusion", "sudden vision loss" | CRITICAL |
| Respiratory | "severe breathing difficulty", "cannot breathe", "gasping", "blue lips", "severe asthma attack" | CRITICAL |
| Neurological | "worst headache of life", "sudden severe headache", "loss of consciousness", "seizure" | CRITICAL |
| Hemorrhage | "vomiting blood", "coughing blood", "severe uncontrolled bleeding", "blood in stool" | CRITICAL |
| Trauma | "severe injury", "major accident", "penetrating wound", "head injury with confusion" | CRITICAL |
| Anaphylaxis | "throat closing", "difficulty swallowing", "swelling of face", "severe allergic reaction" | CRITICAL |

### 2.3 Emergency Response Format

```json
{
  "is_emergency": true,
  "emergency_type": "cardiac",
  "severity": "critical",
  "message": "Potential emergency warning detected: chest pain symptoms. Please seek immediate medical attention. Call your local emergency number (911/112) or go to the nearest emergency room.",
  "predictions": null,
  "follow_up_questions": null,
  "disclaimer": "This system cannot assess emergencies. Only a healthcare professional can evaluate your condition."
}
```

### 2.4 UI Requirements for Emergency

- Full-screen red banner with emergency icon
- Large, bold text: "POTENTIAL EMERGENCY DETECTED"
- Clear instruction: "Call emergency services NOW"
- Button to find nearest emergency room (if geolocation available)
- **NO prediction cards shown**
- **NO reassurance language**

---

## 3. Negation Handling Safety

### 3.1 The Risk

Without proper negation detection:

- User: "I have fever but no cough"
- Bad system: Encodes cough as PRESENT
- Result: May suggest pneumonia instead of viral fever

### 3.2 Implementation Requirements

1. **Rule-based layer:** NegEx patterns for common negation cues
2. **ML layer:** BERT token classification for complex negation
3. **Validation:** Unit tests must cover at least 50 negation patterns
4. **Logging:** Log all negation detections for audit

### 3.3 Test Cases

| Input | Expected Positive | Expected Negative |
|-------|-------------------|-------------------|
| "I have fever but no cough" | [fever] | [cough] |
| "No headache, just nausea" | [nausea] | [headache] |
| "I don't have any chest pain" | [] | [chest_pain] |
| "Fever present, cough absent" | [fever] | [cough] |
| "Denied vomiting, reports diarrhea" | [diarrhea] | [vomiting] |

---

## 4. Confidence and Uncertainty Communication

### 4.1 Score vs. Probability

**The model outputs are "model scores", NOT medical probabilities.**

- If model is well-calibrated: Display as "Confidence: 62%"
- If model is not calibrated: Display as "Model Score: 0.62"
- Never present scores as "62% chance you have Dengue"

### 4.2 Low Confidence Handling

If top prediction confidence < 0.40:

1. Flag as "Low Confidence Assessment"
2. Suggest providing more symptoms
3. Recommend consulting a doctor regardless
4. Do not present as reliable

### 4.3 Uncertainty Language

| Good | Bad |
|------|-----|
| "The model suggests Dengue as a possibility" | "You have Dengue" |
| "Symptoms are consistent with several conditions" | "This is definitely malaria" |
| "Consider consulting a doctor for confirmation" | "No need to see a doctor" |
| "AI-assisted preliminary assessment" | "Medical diagnosis" |

---

## 5. Image Analysis Safety

### 5.1 Limitations to Communicate

For every image classification:

1. "This is an AI-assisted image classification, NOT a medical diagnosis"
2. "Image quality, lighting, and angle affect accuracy"
3. "Many skin conditions look similar visually"
4. "A dermatologist can provide accurate diagnosis"

### 5.2 Low Confidence Images

If model confidence < 0.50:

```
"Image quality or model confidence is insufficient for a reliable assessment.
Please consult a dermatologist or healthcare provider for an in-person examination."
```

### 5.3 High-Risk Class Handling

If model predicts Melanoma or SCC with any confidence:

1. Display prominent warning: "This requires URGENT dermatologist evaluation"
2. Do NOT provide false reassurance
3. Include skin cancer screening resources
4. Flag for highest priority follow-up

---

## 6. Report Safety

Every generated PDF report must include:

1. **Medical Disclaimer** (full page or prominent section)
2. **Emergency Warning** (if applicable)
3. **Confidence Levels** for each prediction
4. **Limitations Section** explaining what the AI cannot do
5. **Recommendation to Consult Professional** on every page footer
6. **Date and Time** of assessment
7. **System Version** for traceability

---

## 7. Data Privacy

### 7.1 What We Store

- Session ID (UUID, anonymous)
- Extracted symptoms (no raw text if possible)
- Predictions and confidence scores
- Timestamps

### 7.2 What We Do NOT Store

- User names, emails, addresses
- Raw audio recordings (processed and discarded)
- Raw images (processed and discarded unless user opts in)
- IP addresses (anonymized)

### 7.3 Retention Policy

- Assessment data: 30 days, then anonymized
- Reports: Available for download for 7 days
- Logs: 90 days for debugging, then purged

---

## 8. Bias and Fairness

### 8.1 Known Limitations

1. **Dataset bias:** Kaggle dataset may not represent all populations equally
2. **Language bias:** Primarily English; medical terminology varies by region
3. **Image bias:** HAM10000 is predominantly light-skinned dermoscopy images
4. **Age bias:** Symptom presentations differ by age; model may underperform for pediatric or geriatric patients

### 8.2 Mitigation Strategies

1. Display demographic limitations in UI
2. Use PAD-UFES-20 (diverse skin types) for image fine-tuning
3. Flag predictions for underrepresented populations
4. Continuous monitoring for demographic performance disparities

---

## 9. Audit and Compliance

### 9.1 Logging Requirements

Every assessment must log:
- Timestamp
- Session ID
- Input type (text/voice/image)
- Emergency flag (true/false)
- Top-3 predictions with confidence
- Any errors or anomalies

### 9.2 Review Process

- Monthly review of emergency cases
- Quarterly bias audit
- Annual safety assessment by medical advisor (if available)

---

## 10. User-Facing Safety Messages

### 10.1 Landing Page

```
IMPORTANT: This AI Healthcare Assistant provides preliminary assessments only.
It is NOT a substitute for professional medical advice, diagnosis, or treatment.
Always seek the advice of your physician or other qualified health provider.
If you believe you have a medical emergency, call your local emergency number immediately.
```

### 10.2 Assessment Page

```
By proceeding, you understand that:
- This tool does not diagnose diseases
- Predictions are based on limited information
- You should consult a healthcare professional for any health concerns
- Emergency symptoms require immediate medical attention
```

### 10.3 Report Footer

```
---
Generated by AI Healthcare Assistant v1.0.0
This report is for informational purposes only and does not constitute medical advice.
Please consult a qualified healthcare professional for diagnosis and treatment.
If you are experiencing a medical emergency, call 911 (or your local emergency number).
---
```

---

*This safety document is a living document. Review and update regularly.*
*Last updated: 2026-08-20*
