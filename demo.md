# HealthBridge — Competition Write-Up

**Gemma 4 Good Hackathon · May 2026 · Track: Health**

---

## The Problem: 4.5 Billion People Without Adequate Healthcare

More than **4.5 billion people** worldwide lack access to adequate healthcare. The barriers are not purely geographic — they are linguistic and informational.

- **1.5 billion people** speak a language that most online medical resources do not support.
- In rural South Asia, Sub-Saharan Africa, and Latin America, someone experiencing worrying symptoms has no reliable way to tell: *Is this an emergency, or can I wait?*
- People who cannot read pill labels or prescriptions are at real risk of medication errors.
- Without triage guidance, communities either flood ERs with non-emergencies (draining scarce resources) or, worse, dismiss life-threatening symptoms like stroke or sepsis.

**The information gap kills.** Not because medicine is unavailable, but because health knowledge is locked behind language and literacy barriers.

---

## The Solution: HealthBridge

HealthBridge is a **free, multilingual, multimodal health literacy assistant** — a browser-based app that gives anyone, anywhere, plain-language health guidance in their own language within seconds.

A user can:
1. **Type** their symptoms — in any language, any dialect.
2. **Upload a photo** — a rash, a wound, a pill packet, a prescription label, an eye condition.
3. Receive in return:
   - A **plain-language explanation** (no jargon) of what may be happening.
   - A colour-coded **urgency triage**: Home Care / See a Doctor / Emergency.
   - **Concrete next steps** they can act on immediately.
   - All of this **in their chosen language**.

No app download. No medical background needed. No cost.

---

## How Gemma 4 Makes This Possible

Gemma 4 (`gemma-4-31b-it`) is not just the most capable open model available — it is the *only* model with the combination of features that HealthBridge requires:

| Gemma 4 Capability | Why It Is Critical for HealthBridge |
|---|---|
| **Native multimodality** | A single API call handles both a photo of a rash AND the user's text description, producing a unified response. Previous models required separate vision and language calls. |
| **140+ language support** | Communities in Hindi, Bengali, Swahili, Tamil, Arabic, and dozens more get answers that feel natural, not machine-translated. |
| **Open weights** | HealthBridge can be deployed locally on a clinic laptop in a region with no internet access — a critical property for last-mile health delivery. |
| **Strong instruction following** | The structured triage output (urgency level, next steps, reassurance) is reliably formatted, enabling programmatic parsing and downstream actions. |
| **Responsible design** | Gemma 4's safety training aligns with HealthBridge's core requirement: never diagnose definitively, always recommend professional care for serious symptoms. |

Without Gemma 4's multimodal capability, image-based queries (pill identification, rash analysis) would require a separate vision model, doubling infrastructure complexity and cost. Without its multilingual depth, the 10 supported languages would require separate translation pipelines. Gemma 4 collapses this to a single, elegant API call.

---

## Key Features

### Multimodal Input
Users upload photos of rashes, wounds, pill bottles, prescription labels, or eye conditions alongside — or instead of — a text description. Gemma 4 analyses both modalities together.

### Urgency Triage
Every response includes a colour-coded urgency classification:
- **HOME CARE** (green) — manage at home with rest, hydration, OTC medication.
- **SEE A DOCTOR** (orange) — visit a clinic within 24–48 hours.
- **EMERGENCY** (red) — call emergency services or go to an ER immediately.

This single signal helps users cut through uncertainty about the severity of what they're experiencing.

### Plain Language
The system prompt explicitly instructs Gemma 4 to strip medical jargon and explain conditions as you would to a friend with no medical background. Hedged language ("this may be", "could indicate") prevents false confidence while still being informative.

### 10 Languages
English, Hindi, Spanish, French, Arabic, Portuguese, Bengali, Swahili, Mandarin Chinese, and Tamil — covering roughly 4 billion native speakers.

### Graceful Fallback
If Gemma 4 quota is exhausted, the app automatically falls back to `gemini-2.0-flash` so judges and users always get a response.

---

## Impact Potential

**Conservative scenario:** 300 million people annually experience a health scare where they cannot access language-appropriate guidance. HealthBridge addresses this directly.

- A 5% improvement in correct triage decisions (emergency vs. wait-and-see) across this population translates to **15 million better decisions per year**.
- Reduced unnecessary ER visits free up resources for genuine emergencies.
- Faster recognition of stroke, sepsis, and anaphylaxis symptoms saves lives in the critical window before professional care is reached.

**Scalability:** The app is a single Python file. It can be deployed as:
- A HuggingFace Space (browser-based, free, global).
- A WhatsApp or Telegram bot (no browser required — critical for 2G users).
- A locally-run model on a clinic laptop (using Gemma 4 open weights with no internet dependency).

---

## Responsible AI Design

HealthBridge was built with guardrails as a first-class concern, not an afterthought:

1. **No definitive diagnosis.** Every response uses hedged language ("may indicate", "could be consistent with"). The model is explicitly instructed never to say "you have X".
2. **Mandatory professional referral.** Every response ends with a disclaimer recommending professional medical consultation. Emergency triage always instructs the user to call emergency services.
3. **No data retention.** The app stores nothing. Images and text are sent to the Google AI API and immediately discarded. No session logging, no database.
4. **Cultural sensitivity.** The system prompt instructs Gemma 4 to avoid assumptions about available healthcare resources, economic status, or cultural practices.
5. **Transparent limitations.** The "How it works" section in the app explicitly states what HealthBridge cannot do and why.

---

## Technical Architecture

```
User (browser)
    │  text description + optional image
    ▼
Streamlit frontend  (app.py — single file, ~410 lines)
    │
    ▼
google-genai SDK
    │  multimodal content: [image_part, text_prompt]
    ▼
Gemma 4 API  (gemma-4-31b-it via Google AI Studio)
    │
    ▼
Structured markdown response
    ├── ## What Might Be Happening
    ├── ## Urgency Level  ←─ parsed to colour-coded badge
    ├── ## Suggested Next Steps
    └── ## A Word of Reassurance
```

Total dependencies: 4 packages (`google-genai`, `streamlit`, `Pillow`, `python-dotenv`).

---

## Links

- **GitHub:** https://github.com/l69d/healthbridge
- **Live Demo:** [HuggingFace Space — add after deployment]
- **Hackathon:** https://www.kaggle.com/competitions/gemma-4-good-hackathon

---

*Built by Karthik Gowda for the Gemma 4 Good Hackathon, May 2026.*

*"The best medicine is knowledge — in the right language, at the right time."*
