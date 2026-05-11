# Running HealthBridge

## Quick Start

1. Get a free API key from https://aistudio.google.com/app/apikey
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your API key:
   ```bash
   export GOOGLE_API_KEY="your-key"
   ```
4. Launch the app:
   ```bash
   streamlit run app.py
   ```
5. Open http://localhost:8501 in your browser.

The API key can also be entered directly in the sidebar — no environment variable required.

## HuggingFace Spaces Deployment

The app is deployed at: [add URL after deployment]

Steps to deploy your own copy:
1. Fork this repo to your GitHub account.
2. Create a new Space at https://huggingface.co/spaces (Streamlit SDK).
3. Link the Space to your fork.
4. Add `GOOGLE_API_KEY` as a Secret in the Space settings.
5. The Space builds automatically — takes ~2 minutes.

## Kaggle / Notebook Deployment

```python
# Install inside a Kaggle notebook
!pip install google-genai streamlit pillow python-dotenv pyngrok -q

# Tunnel a public URL
from pyngrok import ngrok
ngrok.set_auth_token("YOUR_NGROK_TOKEN")
public_url = ngrok.connect(8501)
print("HealthBridge URL:", public_url)

!streamlit run app.py &
```

## Model Details

| Role | Model ID | Notes |
|------|----------|-------|
| Primary | `gemma-4-31b-it` | Google DeepMind — multimodal, 140+ languages |
| Fallback | `gemini-2.0-flash` | Same API, broader quota availability |

Both models are accessed through the Google AI Studio API (free tier).

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes (or enter in sidebar) | Google AI Studio API key |

## Troubleshooting

**"google-genai package not installed"** — run `pip install google-genai`.

**"Gemma 4 not available"** — the app auto-falls back to `gemini-2.0-flash`. Gemma 4 access may require allowlisting in Google AI Studio.

**Image upload fails** — ensure image is JPG, PNG, WEBP, or BMP and under 20 MB.
