from pydantic import BaseModel, Field
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ==========================================
# PYDANTIC MODELS (For API & AI Structured Output)
# ==========================================

class ComplaintDetails(BaseModel):
    product_name: Optional[str] = Field(None, description="Name of the pharmaceutical product")
    product_strength: Optional[str] = Field(None, description="Strength or grade (e.g., 500 mg, IP/BP)")
    batch_number: Optional[str] = Field(None, description="Batch or Lot number")
    mfg_date: Optional[str] = Field(None, description="Manufacturing date (MM/YYYY or DD/MM/YYYY)")
    exp_date: Optional[str] = Field(None, description="Expiry date (MM/YYYY or DD/MM/YYYY)")
    affected_quantity: Optional[str] = Field(None, description="Quantity affected (e.g., 48 capsules, 50 kg)")
    complaint_description: Optional[str] = Field(None, description="Detailed description of the issue")

class RiskAssessment(BaseModel):
    severity: Optional[str] = Field(None, description="Severity: Critical, Major, or Minor")
    next_action: Optional[str] = Field(None, description="Recommended next steps (e.g., Route to QA Investigation)")
    risk_details: Optional[str] = Field(None, description="Reasoning based on the complaint details")

class AgentState(BaseModel):
    """The full state passed back and forth between React and FastAPI"""
    complaint_details: ComplaintDetails
    risk_assessment: RiskAssessment

class ChatRequest(BaseModel):
    """Payload received from frontend when user types a prompt"""
    prompt: str
    current_state: AgentState

# ==========================================
# SQLALCHEMY MODELS (For MySQL/Postgres)
# ==========================================

Base = declarative_base()

class DBComplaint(Base):
    __tablename__ = "complaints"
    
    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(255))
    product_strength = Column(String(100))
    batch_number = Column(String(100))
    mfg_date = Column(String(50))
    exp_date = Column(String(50))
    affected_quantity = Column(String(100))
    complaint_description = Column(Text)
    severity = Column(String(50))
    next_action = Column(String(255))
    risk_details = Column(Text)

# Note: Replace this with your actual MySQL/Postgres URL
# Format: "mysql+pymysql://user:password@localhost/dbname"
DATABASE_URL = "sqlite:///./complaints.db" # Using SQLite for easy local testing

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)