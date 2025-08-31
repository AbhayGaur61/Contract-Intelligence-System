import os
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any
from motor.motor_asyncio import AsyncIOMotorCollection
from app.core.database import get_database
from app.schemas.contract import (
    ContractData, ProcessingStatus, ContractFilter, 
    ContractListResponse, PartyInfo, FinancialDetails,
    PaymentStructure, RevenueClassification, ServiceLevelAgreement
)
from app.services.scoring_service import ContractScoringService
import glob

class ContractService:
    def __init__(self):
        self.db = get_database()
        self.collection: AsyncIOMotorCollection = self.db.contracts
        self.scoring_service = ContractScoringService()
        self.upload_dir = "uploaded_contracts"
        self.results_dir = "results"
        
        # Ensure directories exist
        os.makedirs(self.upload_dir, exist_ok=True)
        os.makedirs(self.results_dir, exist_ok=True)

    async def create_contract(self, filename: str, file_path: str) -> ContractData:
        """Create a new contract record in the database."""
        contract_id = str(uuid.uuid4())
        
        contract_data = ContractData(
            contract_id=contract_id,
            filename=filename,
            upload_date=datetime.utcnow(),
            processing_status=ProcessingStatus.PENDING,
            confidence_scores={},
            parties=[],
            overall_score=0.0,
            missing_fields=[],
            gap_analysis={}
        )
        
        # Save to MongoDB
        await self.collection.insert_one(contract_data.dict())
        
        return contract_data

    async def get_contract(self, contract_id: str) -> Optional[ContractData]:
        """Retrieve a contract by ID."""
        contract_doc = await self.collection.find_one({"contract_id": contract_id})
        if contract_doc:
            return ContractData(**contract_doc)
        return None

    async def update_contract_status(self, contract_id: str, status: ProcessingStatus, 
                                   progress: Optional[float] = None, 
                                   error_details: Optional[str] = None) -> bool:
        """Update contract processing status."""
        update_data = {
            "processing_status": status,
            "updated_at": datetime.utcnow()
        }
        
        if progress is not None:
            update_data["progress"] = progress
        if error_details:
            update_data["error_details"] = error_details
            
        result = await self.collection.update_one(
            {"contract_id": contract_id},
            {"$set": update_data}
        )
        return result.modified_count > 0

    async def update_contract_data(self, contract_id: str, parsed_data: Dict[str, Any]) -> bool:
        """Update contract with parsed data and calculate score."""
        # Calculate confidence scores
        confidence_scores = self._calculate_confidence_scores(parsed_data)
        
        # Calculate overall score using scoring service
        score_result = self.scoring_service.score_contract(parsed_data)
        
        update_data = {
            "processing_status": ProcessingStatus.COMPLETED,
            "confidence_scores": confidence_scores,
            "overall_score": score_result["percentage"],
            "missing_fields": score_result["missing_clauses"],
            "gap_analysis": score_result,
            "updated_at": datetime.utcnow(),
            **parsed_data
        }
        
        result = await self.collection.update_one(
            {"contract_id": contract_id},
            {"$set": update_data}
        )
        return result.modified_count > 0

    async def list_contracts(self, filters: ContractFilter) -> ContractListResponse:
        """List contracts with filtering and pagination."""
        # Build MongoDB query
        query = {}
        
        if filters.status:
            query["processing_status"] = filters.status
        
        if filters.date_from or filters.date_to:
            date_query = {}
            if filters.date_from:
                date_query["$gte"] = filters.date_from
            if filters.date_to:
                date_query["$lte"] = filters.date_to
            query["upload_date"] = date_query
        
        if filters.min_score is not None or filters.max_score is not None:
            score_query = {}
            if filters.min_score is not None:
                score_query["$gte"] = filters.min_score
            if filters.max_score is not None:
                score_query["$lte"] = filters.max_score
            query["overall_score"] = score_query
        
        if filters.search_query:
            query["$or"] = [
                {"filename": {"$regex": filters.search_query, "$options": "i"}},
                {"parties.name": {"$regex": filters.search_query, "$options": "i"}}
            ]
        
        # Count total documents
        total_contracts = await self.collection.count_documents(query)
        
        # Apply pagination
        skip = (filters.page - 1) * filters.page_size
        cursor = self.collection.find(query).skip(skip).limit(filters.page_size)
        
        # Sort by upload date (newest first)
        cursor = cursor.sort("upload_date", -1)
        
        contracts = []
        async for doc in cursor:
            contracts.append(ContractData(**doc))
        
        total_pages = (total_contracts + filters.page_size - 1) // filters.page_size
        
        return ContractListResponse(
            total_contracts=total_contracts,
            contracts=contracts,
            page=filters.page,
            page_size=filters.page_size,
            total_pages=total_pages
        )

    async def delete_contract(self, contract_id: str) -> bool:
        """Delete a contract and its associated files."""
        # Remove from MongoDB
        result = await self.collection.delete_one({"contract_id": contract_id})
        
        if result.deleted_count > 0:
            # Remove uploaded file
            uploaded_file = os.path.join(self.upload_dir, f"{contract_id}_*")
            for file_path in glob.glob(uploaded_file):
                try:
                    os.remove(file_path)
                except OSError:
                    pass
            
            # Remove result file
            result_file = os.path.join(self.results_dir, f"{contract_id}.json")
            try:
                os.remove(result_file)
            except OSError:
                pass
            
            return True
        return False

    def _calculate_confidence_scores(self, parsed_data: Dict[str, Any]) -> Dict[str, float]:
        """Calculate confidence scores for extracted fields."""
        confidence_scores = {}
        
        # Party identification confidence
        if parsed_data.get("parties"):
            confidence_scores["parties"] = min(0.9, 0.5 + len(parsed_data["parties"]) * 0.1)
        else:
            confidence_scores["parties"] = 0.0
        
        # Financial details confidence
        if parsed_data.get("financial_details"):
            financial = parsed_data["financial_details"]
            confidence_scores["financial"] = 0.0
            if financial.get("total_contract_value"):
                confidence_scores["financial"] += 0.3
            if financial.get("line_items"):
                confidence_scores["financial"] += 0.3
            if financial.get("currency"):
                confidence_scores["financial"] += 0.2
            if financial.get("payment_terms"):
                confidence_scores["financial"] += 0.2
        else:
            confidence_scores["financial"] = 0.0
        
        # Payment structure confidence
        if parsed_data.get("payment_structure"):
            payment = parsed_data["payment_structure"]
            confidence_scores["payment"] = 0.0
            if payment.get("payment_terms"):
                confidence_scores["payment"] += 0.5
            if payment.get("payment_schedule"):
                confidence_scores["payment"] += 0.3
            if payment.get("due_dates"):
                confidence_scores["payment"] += 0.2
        else:
            confidence_scores["payment"] = 0.0
        
        # SLA confidence
        if parsed_data.get("service_level_agreement"):
            sla = parsed_data["service_level_agreement"]
            confidence_scores["sla"] = 0.0
            if sla.get("performance_metrics"):
                confidence_scores["sla"] += 0.4
            if sla.get("penalty_clauses"):
                confidence_scores["sla"] += 0.3
            if sla.get("support_terms"):
                confidence_scores["sla"] += 0.3
        else:
            confidence_scores["sla"] = 0.0
        
        # Contact information confidence
        if parsed_data.get("account_info") and parsed_data["account_info"].get("contact_info"):
            confidence_scores["contact"] = 0.8
        else:
            confidence_scores["contact"] = 0.0
        
        return confidence_scores

    async def get_contract_stats(self) -> Dict[str, Any]:
        """Get contract processing statistics."""
        pipeline = [
            {
                "$group": {
                    "_id": "$processing_status",
                    "count": {"$sum": 1},
                    "avg_score": {"$avg": "$overall_score"}
                }
            }
        ]
        
        stats = await self.collection.aggregate(pipeline).to_list(None)
        
        # Calculate total contracts
        total = await self.collection.count_documents({})
        
        # Calculate average score
        avg_score = await self.collection.aggregate([
            {"$match": {"overall_score": {"$exists": True}}},
            {"$group": {"_id": None, "avg": {"$avg": "$overall_score"}}}
        ]).to_list(None)
        
        avg_overall = avg_score[0]["avg"] if avg_score else 0
        
        return {
            "total_contracts": total,
            "average_score": round(avg_overall, 2),
            "status_breakdown": {stat["_id"]: stat["count"] for stat in stats}
        }
