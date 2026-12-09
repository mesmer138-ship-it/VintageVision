# VintageVision

VintageVision analyzes clothing photos to identify likely fashion eras, style characteristics, and shopping suggestions.

**Live demo:** https://vintagevision-1008140415294.us-west1.run.app

<table>
  <tr>
    <td valign="top"><img width="360" alt="Uploading a photo" src="https://github.com/user-attachments/assets/710d0917-495e-4718-a5fc-a4c109b7ad83" /></td>
    <td valign="top"><img width="366" alt="Analysis result: 1960s" src="https://github.com/user-attachments/assets/3c9f9510-6c53-4c2e-a725-48f6a5f78b84" /></td>
  </tr>
</table>

## How it works

```mermaid
flowchart LR
    A[Browser: upload photo] --> B[FastAPI /analyze]
    B --> C[Validate file]
    C --> D[Google Cloud Vision]
    D --> E[Gemini: era analysis]
    E --> F[Parse and validate JSON]
    F --> A
```

1. The browser uploads an image to the FastAPI `/analyze` endpoint.
2. The backend validates file type and size, then applies per-IP rate limiting.
3. Google Cloud Vision extracts clothing labels, filtering out labels below 0.7 confidence.
4. Gemini analyzes the image and returns structured JSON containing era predictions, style tags, rationale, and shopping suggestions.
5. The backend validates the response and provides a fallback if parsing fails.

## Tech stack

- **Backend:** Python, FastAPI, slowapi
- **AI:** Google Cloud Vision API, Gemini API
- **Frontend:** HTML, CSS, JavaScript
- **Deployment:** Docker, Google Cloud Run, Secret Manager

## Engineering decisions

- **Vision + Gemini:** Vision provides structured image labels; Gemini uses the image and labels for era analysis.
- **Reliable output:** JSON parsing, fallback responses, and backend-enforced clothing detection prevent malformed model output from breaking the frontend.
- **Security:** File validation, rate limiting, and Google Secret Manager protect the application and API credentials.
- **Cost control:** Cloud Run instance limits, API free-tier usage, and budget alerts help manage operating costs.
- **Search links:** The frontend builds eBay, Etsy, and Depop search URLs from model-generated phrases rather than relying on potentially fabricated URLs.

## Testing

| Test | Result |
|---|---|
| YSL Mondrian dress (1966) | 1960s, 98% |
| 1970s wide-leg jeans | 1970s, 92% |
| Nike Tech Fleece | 2010s, 85% |
| Burger / non-clothing image | Rejected as no clothing detected |
| Dark or blurry image | Graceful fallback |
| PDF upload | HTTP 400 |
| Rate limit exceeded | HTTP 429 |

## Running locally

```bash
git clone https://github.com/mesmer138-ship-it/vintagevision.git
cd vintagevision
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file containing your Gemini API key:

```ini
Gemini_key=your_key_here
```

Configure Google Cloud credentials for Vision:

```bash
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

Start the server:

```bash
uvicorn main:app --reload
```

Open http://127.0.0.1:8000.

