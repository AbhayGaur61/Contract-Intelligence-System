# backend/app/api/contracts.py
import os
import uuid
import sys
from fastapi import APIRouter, UploadFile, File, HTTPException, Query, Depends
from fastapi.responses import FileResponse
from celery.result import AsyncResult
from app.core.celery_app import celery_app
from app.services.contract_service import ContractService
from app.schemas.contract import (
    ContractUploadResponse, ContractStatusResponse, 
    ContractListResponse, ContractFilter, ProcessingStatus
)
from typing import List, Dict, Any, Optional
from datetime import datetime

router = APIRouter()

# Initialize contract service
contract_service = ContractService()

UPLOAD_DIR = "uploaded_contracts"
RESULTS_DIR = "results"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)


@router.post("/upload", response_model=ContractUploadResponse)
async def upload_contract(file: UploadFile = File(...)):
    """
    Upload a contract file and trigger async parsing with Celery.
    Returns contract_id and task_id for tracking.
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Validate file size (50MB limit)
    file_size = 0
    file_content = await file.read()
    file_size = len(file_content)
    
    if file_size > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")
    
    # Generate unique ID for file
    contract_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{contract_id}_{file.filename}")
    
    # Save file to disk
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    # Create contract record in database
    contract_data = await contract_service.create_contract(file.filename, file_path)
    
    # Trigger async Celery task
    task = celery_app.send_task("parse_contract", args=[file_path, contract_id])
    
    return ContractUploadResponse(
        contract_id=contract_id,
        task_id=task.id,
        status="processing",
        message="Contract uploaded successfully and processing started"
    )


@router.get("/status/{contract_id}", response_model=ContractStatusResponse)
async def get_contract_status(contract_id: str):
    """
    Check the processing status of a specific contract.
    """
    # Get contract from database
    contract = await contract_service.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    return ContractStatusResponse(
        contract_id=contract_id,
        status=contract.processing_status,
        progress=getattr(contract, 'progress', None),
        error_details=getattr(contract, 'error_details', None),
        estimated_completion=None  # Could be enhanced with actual estimation
    )


@router.get("/{contract_id}")
async def get_contract(contract_id: str):
    """
    Fetch parsed contract data for a specific contract.
    """
    # Get contract from database
    contract = await contract_service.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    if contract.processing_status != ProcessingStatus.COMPLETED:
        raise HTTPException(
            status_code=400, 
            detail=f"Contract processing not complete. Current status: {contract.processing_status}"
        )
    
    return {
        "contract_id": contract_id,
        "data": contract.dict(),
        "status": "success"
    }


@router.get("/", response_model=ContractListResponse)
async def list_contracts(
    status: Optional[ProcessingStatus] = Query(None, description="Filter by processing status"),
    date_from: Optional[datetime] = Query(None, description="Filter contracts from this date"),
    date_to: Optional[datetime] = Query(None, description="Filter contracts until this date"),
    min_score: Optional[float] = Query(None, description="Minimum overall score"),
    max_score: Optional[float] = Query(None, description="Maximum overall score"),
    search_query: Optional[str] = Query(None, description="Search in filename and party names"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page")
):
    """
    List all contracts with filtering, sorting, and pagination capabilities.
    """
    filters = ContractFilter(
        status=status,
        date_from=date_from,
        date_to=date_to,
        min_score=min_score,
        max_score=max_score,
        search_query=search_query,
        page=page,
        page_size=page_size
    )
    
    return await contract_service.list_contracts(filters)


@router.get("/{contract_id}/download")
async def download_contract(contract_id: str):
    """
    Download the original PDF file for a specific contract.
    """
    # Get contract from database to verify it exists
    contract = await contract_service.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    # Find the contract file in the uploaded_contracts directory
    contract_file = None
    if os.path.exists(UPLOAD_DIR):
        for filename in os.listdir(UPLOAD_DIR):
            if filename.startswith(f"{contract_id}_"):
                contract_file = filename
                break
    
    if not contract_file:
        raise HTTPException(status_code=404, detail="Contract file not found")
    
    file_path = os.path.join(UPLOAD_DIR, contract_file)
    
    # Return the file as a download
    return FileResponse(
        path=file_path,
        filename=contract_file,
        media_type='application/pdf'
    )


@router.delete("/{contract_id}")
async def delete_contract(contract_id: str):
    """
    Delete a contract and its associated files.
    """
    success = await contract_service.delete_contract(contract_id)
    if not success:
        raise HTTPException(status_code=404, detail="Contract not found")
    
    return {"message": "Contract deleted successfully", "contract_id": contract_id}


@router.get("/stats/summary")
async def get_contract_stats():
    """
    Get contract processing statistics and metrics.
    """
    return await contract_service.get_contract_stats()


@router.get("/task/{task_id}/status")
def get_task_status(task_id: str):
    """
    Check the status and result of a Celery task.
    """
    task_result = AsyncResult(task_id, app=celery_app)
    
    if task_result.state == "PENDING":
        return {"task_id": task_id, "status": "pending"}
    elif task_result.state == "STARTED":
        return {"task_id": task_id, "status": "processing"}
    elif task_result.state == "SUCCESS":
        return {
            "task_id": task_id,
            "status": "completed",
            "result": task_result.result
        }
    elif task_result.state == "FAILURE":
        return {
            "task_id": task_id,
            "status": "failed",
            "error": str(task_result.result)
        }
    else:
        return {"task_id": task_id, "status": task_result.state}