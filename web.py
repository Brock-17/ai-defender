import os
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from agent import analyze_and_defend_code

app = FastAPI(title="AI Cyberattack Defender API")

# Setup directories for static files and templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# Create directories if they don't exist
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Setup templates
templates = Jinja2Templates(directory=TEMPLATES_DIR)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Serves the main frontend page."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/analyze")
async def analyze_file(file: UploadFile = File(...)):
    """
    Endpoint to receive a file, analyze it, and return the results.
    """
    try:
        content = await file.read()
        try:
            # Try decoding as text
            text_content = content.decode('utf-8')
        except UnicodeDecodeError:
            return JSONResponse(
                status_code=400,
                content={"error": "File must be a text file containing code."}
            )
            
        print(f"[*] Analyzing file uploaded via web: {file.filename}")
        is_malicious, malware_type, rewritten_code, report = analyze_and_defend_code(file.filename, text_content)
        
        status = "MALICIOUS" if is_malicious else "SAFE"
        
        return {
            "status": status,
            "filename": file.filename,
            "type": malware_type,
            "report": report,
            "original_code": text_content if is_malicious else None,
            "rewritten_code": rewritten_code if is_malicious else None
        }
    except Exception as e:
        print(f"[!] Error in analyze endpoint: {e}")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)}
        )

if __name__ == "__main__":
    import uvicorn
    # Make sure to run with: uvicorn web:app --reload
    print("[*] Starting Web Server...")
    uvicorn.run("web:app", host="0.0.0.0", port=8000, reload=True)
