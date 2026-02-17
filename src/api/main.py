import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from typing import Dict, Any
import shutil
from src.agents.billing_automation_agent import BillingAutomationAgent
from src.utils.logger import log

app = FastAPI(
    title="Healthcare Billing AI Automation API",
    description="AI-powered healthcare billing automation system",
    version="1.0.0"
)

agent = BillingAutomationAgent()

@app.get("/")
async def root():
    return {
        "message": "Healthcare Billing AI Automation API",
        "version": "1.0.0",
        "status": "running"
    }

@app.post("/process-eob")
async def process_eob(file: UploadFile = File(...)):
    try:
        upload_dir = Path("data/raw")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = upload_dir / file.filename
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        log.info(f"Processing uploaded EOB: {file.filename}")
        result = agent.process_eob_document(str(file_path))
        return JSONResponse(content=result)
        
    except Exception as e:
        log.error(f"Error processing EOB: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/process-claim")
async def process_claim(claim_data: Dict[str, Any]):
    try:
        result = agent.process_claim_lifecycle(claim_data)
        return JSONResponse(content=result)
    except Exception as e:
        log.error(f"Error processing claim: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/denial-insights")
async def get_denial_insights():
    try:
        insights = agent.generate_denial_insights()
        return JSONResponse(content=insights)
    except Exception as e:
        log.error(f"Error generating insights: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
