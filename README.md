# AI-Powered Customer Complaint Management System

<img width="1892" height="897" alt="Dashboard" src="https://github.com/user-attachments/assets/9367e9b1-2a98-4ec1-99e4-b52def0038a5" />

An AI-powered Quality Management System (QMS) that uses a LangGraph Copilot to automate complaint data extraction and risk assessment from natural language and PDFs.
 
## 🚀 Overview
 
This project is tailored for the pharmaceutical manufacturing industry (API and FDF). It automates the intake, extraction, and risk assessment of customer complaints using a LangGraph-powered AI agent. The system features a strict read-only frontend form that is populated entirely by the AI Copilot, ensuring zero manual data entry and high data integrity.
 
## ✨ Core AI Features
 
- **Log Complaint** — Extracts structured data (product name, batch, dates, quantity) from natural language and generates an automated QA Risk Assessment.
- **Edit Complaint** — Uses LangGraph state management to update specific fields via conversational prompts without losing previously extracted data.
- **Document Extraction** — Parses uploaded PDF files and converts raw document text into structured QMS records.
## 💻 Tech Stack
 
| Layer | Technology |
|---|---|
| Frontend | React (Vite), Redux Toolkit, CSS |
| Backend | Python, FastAPI, SQLAlchemy |
| AI Framework | LangGraph, LangChain |
| LLM | Groq API (`llama-3.3-70b-versatile`) |
| Document Parsing | `pdfplumber` |
 
## 🛠️ Local Setup
 
### Prerequisites
 
- Python 3.10+
- Node.js 18+
- A Groq API key ([console.groq.com](https://console.groq.com))
### 1. Clone the Repository
 
```bash
git clone https://github.com/your-username/your-repo-name.git
cd your-repo-name
```
 
### 2. Backend Setup
 
Navigate to the backend directory and set up your Python environment:
 
```bash
cd backend
pip install -r requirements.txt
```
 
Create a `.env` file in the `backend` directory and add your Groq API key:
 
```env
GROQ_API_KEY=your_actual_api_key_here
```
 
Start the FastAPI server:
 
```bash
python main.py
```
 
The backend API will run.
 
### 3. Frontend Setup
 
Open a new terminal window, navigate to the frontend directory, and install dependencies:
 
```bash
cd frontend
npm install
```
 
Start the Vite development server:
 
```bash
npm run dev
```
 
The frontend React app will run.
