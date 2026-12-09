from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi import Request
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from google.cloud import vision
from google import genai
from google.genai import types
from dotenv import load_dotenv
import json
import os

app = FastAPI()
limiter = Limiter(key_func = get_remote_address)
app.state.limiter = limiter
@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(request:Request, exc:RateLimitExceeded):
    return JSONResponse(
        status_code=429,
        content={"detail":"Too many requests. Please wait a minute."}
    )
app.mount("/static",StaticFiles(directory="static"),name="static")
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
FALLBACK_RESULT = {
    "era_primary": "Unknown",
    "top3_candidates": [],
    "style_tags": [],
    "rationale": "Analysis could not be completed. Please try another photo.",
    "search_queries": [],
    "shopping_tips": [],
}
MAX_BYTES = 10 * 1024 * 1024
vision_client = vision.ImageAnnotatorClient()

load_dotenv()
gemini_client = genai.Client(api_key=os.getenv("Gemini_key"))
Model = 'models/gemini-3.6-flash'

def run_gemini(contents, content_type, labels):
    image_description = ", ".join(label['description'] for label in labels)
    prompt = f"""You are a vintage fashion expert. Analyze the clothing in this photo.
                 If the photo does not show clothing, set era_primary to exactly "No clothing detected",
                 set all list fields to empty lists, and briefly explain in the rationale.
                 Style tags should describe the garments (cut, fabric, details), not the wearer or music subcultures.
                 Google Vision detected these labels: {image_description}
                 Return JSON with exactly these fields:
                - era_primary: string, e.g. "1970s"
                - top3_candidates: a list of {{"era": ..., "confidence":0-1}}
                - style_tags: a list of strings
                - rationale: 2-3 sentences
                - search_queries: 2-3 shopping search phrases
                - shopping_tips: 2-3 short tips
                """
    image_part = types.Part.from_bytes(data=contents, mime_type=content_type)
    response = gemini_client.models.generate_content(model=Model,contents = [prompt,image_part],config = types.GenerateContentConfig(response_mime_type="application/json"))
    try:
        return json.loads(response.text)
    except json.JSONDecodeError:
        return FALLBACK_RESULT

def run_vision(contents):
    description_list = []
    the_image = vision.Image(content = contents)
    response = vision_client.label_detection(image=the_image)
    for label in response.label_annotations:
        description_list.append({"description":label.description, "score":round(label.score,2)})
    return description_list

@app.get("/")
def homepage():
    return FileResponse("static/index.html")

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/analyze")
@limiter.limit("10/minute")
async def analyze(request: Request, image: UploadFile = File(...)):
    if image.content_type not in(ALLOWED_TYPES):
        raise HTTPException(status_code=400,detail="Only JPEG, PNG or WebP images are allowed")
    contents = await image.read()
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image must be 10mb or smaller")
    labels = await run_in_threadpool(run_vision,contents)
    gemini_result = await run_in_threadpool(run_gemini, contents, image.content_type, labels)
    return{"filename":image.filename, "type":image.content_type, "size_bytes":len(contents), "labels":labels, "gemini_result":gemini_result}





    


    






    
