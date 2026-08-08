import os
from typing import TypedDict
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from models import ComplaintDetails, RiskAssessment, AgentState

load_dotenv()

# Initialize the mandatory Groq model
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.1 # Low temperature for factual extraction
)

# Define the internal state dictionary for LangGraph
class GraphState(TypedDict):
    user_input: str
    current_state: dict # The existing form data from the frontend
    updated_complaint: dict # The output of Node 1
    updated_risk: dict # The output of Node 2

# --- NODE 1: Extract and Update Complaint ---
def update_complaint_node(state: GraphState):
    """Takes user prompt and current form data, and updates the form fields."""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are an expert AI assistant for a pharmaceutical Quality Management System.
        Your job is to extract complaint details from the user's input and update the current complaint record.
        
        CURRENT COMPLAINT RECORD:
        {current_state}
        
        INSTRUCTIONS:
        1. If the current record is empty, extract all possible details from the user's input.
        2. If the current record has data, update ONLY the fields mentioned by the user. Preserve all other existing data perfectly.
        3. Extract product name, strength, batch number, dates, quantity, and a description of the issue.
        """),
        ("human", "{user_input}")
    ])
    
    # Enforce structured JSON output matching our Pydantic model
    structured_llm = llm.with_structured_output(ComplaintDetails)
    chain = prompt | structured_llm
    
    result = chain.invoke({
        "current_state": state["current_state"].get("complaint_details", {}),
        "user_input": state["user_input"]
    })
    
    return {"updated_complaint": result.dict()}

# --- NODE 2: Assess Risk ---
def assess_risk_node(state: GraphState):
    """Analyzes the updated complaint and generates a risk assessment."""
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a Quality Assurance expert in pharmaceutical manufacturing.
        Review the following customer complaint and assess the risk.
        
        COMPLAINT DETAILS:
        {updated_complaint}
        
        INSTRUCTIONS:
        1. Determine 'severity' (Minor, Major, Critical). Discolored capsules or API contamination is usually Major/Critical.
        2. Determine 'next_action' (e.g., Route to QA Investigation, Issue Replacement, Recall Batch).
        3. Provide brief 'risk_details' explaining your reasoning.
        """),
        ("human", "Assess the risk for this complaint.")
    ])
    
    structured_llm = llm.with_structured_output(RiskAssessment)
    chain = prompt | structured_llm
    
    result = chain.invoke({
        "updated_complaint": state["updated_complaint"]
    })
    
    return {"updated_risk": result.dict()}

# --- BUILD THE GRAPH ---
workflow = StateGraph(GraphState)

# Add nodes
workflow.add_node("update_complaint", update_complaint_node)
workflow.add_node("assess_risk", assess_risk_node)

# Define flow (Start -> Update Complaint -> Assess Risk -> End)
workflow.set_entry_point("update_complaint")
workflow.add_edge("update_complaint", "assess_risk")
workflow.add_edge("assess_risk", END)

# Compile graph
app = workflow.compile()

def process_agent_request(user_input: str, current_state: AgentState) -> AgentState:
    """Helper function to run the graph and format the output."""
    initial_state = {
        "user_input": user_input,
        "current_state": current_state.dict()
    }
    
    # Run the LangGraph
    final_state = app.invoke(initial_state)
    
    # Return the new state formatted as our Pydantic model
    return AgentState(
        complaint_details=final_state["updated_complaint"],
        risk_assessment=final_state["updated_risk"]
    )