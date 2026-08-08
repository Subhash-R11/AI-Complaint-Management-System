from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import pdfplumber
import io

from models import ChatRequest, AgentState, SessionLocal, DBComplaint
from agent import process_agent_request

app = FastAPI(title="AIVOA AI Agent API")

# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Change to ["http://localhost:3000"] in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/chat", response_model=AgentState)
async def chat_with_agent(request: ChatRequest):
    """
    Handles Log Complaint Tool and Edit Complaint Tool.
    Takes user text and current UI state, returns updated UI state.
    """
    try:
        updated_state = process_agent_request(request.prompt, request.current_state)
        return updated_state
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/upload", response_model=AgentState)
async def upload_document(
    current_state_json: str=Form(...), # Sent as a stringified JSON form-data field
    file: UploadFile = File(...)
):
    """
    Handles Document Extraction Tool.
    Extracts text from PDF and passes it to the AI as a prompt.
    """
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    try:
        # 1. Extract text from PDF using pdfplumber
        content = await file.read()
        extracted_text = ""
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                extracted_text += page.extract_text() + "\n"
                
        # 2. Parse the current state from the frontend
        import json
        from models import AgentState
        current_state_dict = json.loads(current_state_json)
        current_state = AgentState(**current_state_dict)
        
        # 3. Create a prompt for the AI passing the extracted text
        prompt = f"I have uploaded a complaint document. Here is the extracted text: \n\n{extracted_text}"
        
        # 4. Run through LangGraph
        updated_state = process_agent_request(prompt, current_state)
        return updated_state

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/save")
async def save_complaint(state: AgentState, db: Session = Depends(get_db)):
    """Saves the final finalized state to the database."""
    try:
        new_complaint = DBComplaint(
            product_name=state.complaint_details.product_name,
            product_strength=state.complaint_details.product_strength,
            batch_number=state.complaint_details.batch_number,
            mfg_date=state.complaint_details.mfg_date,
            exp_date=state.complaint_details.exp_date,
            affected_quantity=state.complaint_details.affected_quantity,
            complaint_description=state.complaint_details.complaint_description,
            severity=state.risk_assessment.severity,
            next_action=state.risk_assessment.next_action,
            risk_details=state.risk_assessment.risk_details
        )
        db.add(new_complaint)
        db.commit()
        db.refresh(new_complaint)
        return {"status": "success", "id": new_complaint.id}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)