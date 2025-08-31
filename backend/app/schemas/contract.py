# backend/app/schemas/contract.py
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class PartyInfo(BaseModel):
    name: str
    type: str  # customer, vendor, third_party
    legal_entity: Optional[str] = None
    registration_details: Optional[str] = None
    authorized_signatories: List[str] = Field(default_factory=list)
    roles: List[str] = Field(default_factory=list)
    contact_info: Dict[str, str] = Field(default_factory=dict)

class AccountInfo(BaseModel):
    account_number: Optional[str] = None
    billing_details: Dict[str, str] = Field(default_factory=dict)
    references: List[str] = Field(default_factory=list)
    contact_info: Dict[str, str] = Field(default_factory=dict)

class LineItem(BaseModel):
    description: str
    quantity: Optional[float] = None
    unit_price: Optional[float] = None
    total_price: Optional[float] = None
    currency: Optional[str] = None

class FinancialDetails(BaseModel):
    line_items: List[LineItem] = Field(default_factory=list)
    total_contract_value: Optional[float] = None
    currency: Optional[str] = None
    tax_amount: Optional[float] = None
    additional_fees: List[Dict[str, Any]] = Field(default_factory=list)

class PaymentStructure(BaseModel):
    payment_terms: Optional[str] = None  # Net 30, Net 60, etc.
    payment_schedule: List[Dict[str, Any]] = Field(default_factory=list)
    due_dates: List[datetime] = Field(default_factory=list)
    payment_methods: List[str] = Field(default_factory=list)
    banking_details: Dict[str, str] = Field(default_factory=dict)

class RevenueClassification(BaseModel):
    payment_type: str  # recurring, one_time, both
    subscription_model: Optional[str] = None
    billing_cycle: Optional[str] = None
    renewal_terms: Optional[str] = None
    auto_renewal: Optional[bool] = None

class ServiceLevelAgreement(BaseModel):
    performance_metrics: List[str] = Field(default_factory=list)
    benchmarks: Dict[str, Any] = Field(default_factory=dict)
    penalty_clauses: List[str] = Field(default_factory=list)
    remedies: List[str] = Field(default_factory=list)
    support_terms: Optional[str] = None
    maintenance_terms: Optional[str] = None

class ContractData(BaseModel):
    contract_id: str
    filename: str
    upload_date: datetime
    processing_status: ProcessingStatus
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    
    # Extracted data
    parties: List[PartyInfo] = Field(default_factory=list)
    account_info: Optional[AccountInfo] = None
    financial_details: Optional[FinancialDetails] = None
    payment_structure: Optional[PaymentStructure] = None
    revenue_classification: Optional[RevenueClassification] = None
    service_level_agreement: Optional[ServiceLevelAgreement] = None
    
    # Metadata
    effective_date: Optional[datetime] = None
    contract_term: Optional[str] = None
    governing_law: Optional[str] = None
    raw_text: Optional[str] = None
    
    # Scoring
    overall_score: Optional[float] = None
    missing_fields: List[str] = Field(default_factory=list)
    gap_analysis: Dict[str, Any] = Field(default_factory=dict)

class ContractUploadResponse(BaseModel):
    contract_id: str
    task_id: str
    status: str
    message: str

class ContractStatusResponse(BaseModel):
    contract_id: str
    status: ProcessingStatus
    progress: Optional[float] = None
    error_details: Optional[str] = None
    estimated_completion: Optional[datetime] = None

class ContractListResponse(BaseModel):
    total_contracts: int
    contracts: List[ContractData]
    page: int
    page_size: int
    total_pages: int

class ContractFilter(BaseModel):
    status: Optional[ProcessingStatus] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    min_score: Optional[float] = None
    max_score: Optional[float] = None
    search_query: Optional[str] = None
    page: int = 1
    page_size: int = 10