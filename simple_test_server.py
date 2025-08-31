#!/usr/bin/env python3
"""
Simple Test Server for Contract Intelligence API
This is a minimal version to test API endpoints without complex dependencies
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uuid
import json
from datetime import datetime

app = FastAPI(
    title="Contract Intelligence API",
    version="1.0.0",
    description="Contract Intelligence API for parsing, scoring, and managing contracts"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock data storage
contracts_db = {}
tasks_db = {}

# Pydantic models
class ContractAnalysisRequest(BaseModel):
    contract_text: str
    required_clauses: List[str]

class ContractAnalysisResponse(BaseModel):
    score: float
    missing_clauses: List[str]
    details: Dict[str, bool]

class ContractUploadResponse(BaseModel):
    contract_id: str
    task_id: str
    status: str
    message: str

class ContractStatusResponse(BaseModel):
    contract_id: str
    status: str
    progress: Optional[float] = None
    error_details: Optional[str] = None
    estimated_completion: Optional[str] = None

# Health check
@app.get("/")
def root():
    return {"message": "Welcome to Contract Intelligence API"}

# Contracts endpoints
@app.get("/api/v1/contracts/")
def list_contracts():
    """List all contracts"""
    contracts = []
    for contract_id, contract in contracts_db.items():
        contracts.append({
            "contract_id": contract_id,
            "filename": contract.get("filename", "Unknown"),
            "upload_date": contract.get("upload_date", datetime.now().isoformat()),
            "processing_status": contract.get("status", "pending"),
            "confidence_scores": {},
            "parties": [],
            "account_info": None,
            "financial_details": None,
            "payment_structure": None,
            "revenue_classification": None,
            "service_level_agreement": None,
            "effective_date": None,
            "contract_term": None,
            "governing_law": None,
            "raw_text": None,
            "overall_score": 0.0,
            "missing_fields": [],
            "gap_analysis": {}
        })
    
    return {
        "total_contracts": len(contracts),
        "contracts": contracts,
        "page": 1,
        "page_size": 10,
        "total_pages": 1
    }

@app.post("/api/v1/contracts/upload", response_model=ContractUploadResponse)
async def upload_contract(file: UploadFile = File(...)):
    """Upload a contract file"""
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    contract_id = str(uuid.uuid4())
    task_id = str(uuid.uuid4())
    
    # Store contract info
    contracts_db[contract_id] = {
        "filename": file.filename,
        "upload_date": datetime.now().isoformat(),
        "status": "pending"
    }
    
    # Store task info
    tasks_db[task_id] = {
        "contract_id": contract_id,
        "status": "processing"
    }
    
    return ContractUploadResponse(
        contract_id=contract_id,
        task_id=task_id,
        status="processing",
        message="Contract uploaded successfully and processing started"
    )

@app.get("/api/v1/contracts/status/{contract_id}", response_model=ContractStatusResponse)
def get_contract_status(contract_id: str):
    """Get contract processing status"""
    if contract_id not in contracts_db:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    contract = contracts_db[contract_id]
    return ContractStatusResponse(
        contract_id=contract_id,
        status=contract.get("status", "pending"),
        progress=None,
        error_details=None,
        estimated_completion=None
    )

@app.get("/api/v1/contracts/stats/summary")
def get_contract_stats():
    """Get contract statistics"""
    total_contracts = len(contracts_db)
    status_breakdown = {}
    
    for contract in contracts_db.values():
        status = contract.get("status", "pending")
        status_breakdown[status] = status_breakdown.get(status, 0) + 1
    
    return {
        "total_contracts": total_contracts,
        "average_score": 0.0,
        "status_breakdown": status_breakdown
    }

@app.post("/api/v1/contracts/parse-pdf")
async def parse_pdf_contract(file: UploadFile = File(...)):
    """Parse PDF contract"""
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Mock parsing result
    result = {
        "raw_text": "Mock extracted text from PDF",
        "extracted": {
            "parties": ["Party A", "Party B"],
            "financials": ["$1000", "$2000"],
            "payment_terms": "Net 30",
            "sla": "99.9% uptime"
        }
    }
    
    return {"status": "success", "data": result}

# Scoring endpoints
@app.post("/api/v1/scoring/analyze", response_model=ContractAnalysisResponse)
def analyze_contract(request: ContractAnalysisRequest):
    """Perform scoring + gap analysis on a contract"""
    text = request.contract_text.lower()
    required = [c.lower() for c in request.required_clauses]

    found = {clause: (clause in text) for clause in required}
    missing = [clause for clause, present in found.items() if not present]

    score = (len(required) - len(missing)) / len(required) * 100 if required else 0

    return ContractAnalysisResponse(
        score=round(score, 2),
        missing_clauses=missing,
        details=found
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
