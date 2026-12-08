from fastapi import FastAPI, UploadFile, File, HTTPException

app = FastAPI()
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_BYTES = 10 * 1024 * 1024

@app.get("/health")
def health():
    return {"status":"ok"}
@app.post("/analyze")
async def analyze(image: UploadFile = File(...)):
    if image.content_type not in(ALLOWED_TYPES):
        raise HTTPException(status_code=400,detail="Only JPEG, PNG or WebP images are allowed")
    contents = await image.read()
    if len(contents) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Image must be 10mb or smaller")
    return{"filename":image.filename, "type":image.content_type, "size_bytes"
