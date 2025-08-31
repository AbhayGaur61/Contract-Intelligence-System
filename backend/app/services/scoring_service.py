from typing import Dict, List, Any
import re

class ContractScoringService:
    """
    Provides scoring and gap analysis for parsed contracts based on README requirements.
    Implements the weighted scoring system (0-100 points) as specified.
    """

    def __init__(self):
        # Define expected fields and weights as per README requirements
        self.field_weights = {
            # Financial completeness: 30 points
            "financial_completeness": {
                "weight": 30,
                "fields": {
                    "total_contract_value": 10,
                    "line_items": 8,
                    "currency": 4,
                    "tax_information": 4,
                    "additional_fees": 4
                }
            },
            # Party identification: 25 points
            "party_identification": {
                "weight": 25,
                "fields": {
                    "customer_name": 8,
                    "vendor_name": 8,
                    "legal_entities": 5,
                    "authorized_signatories": 4
                }
            },
            # Payment terms clarity: 20 points
            "payment_terms_clarity": {
                "weight": 20,
                "fields": {
                    "payment_terms": 10,
                    "payment_schedule": 5,
                    "due_dates": 3,
                    "payment_methods": 2
                }
            },
            # SLA definition: 15 points
            "sla_definition": {
                "weight": 15,
                "fields": {
                    "performance_metrics": 6,
                    "penalty_clauses": 5,
                    "support_terms": 4
                }
            },
            # Contact information: 10 points
            "contact_information": {
                "weight": 10,
                "fields": {
                    "billing_contact": 5,
                    "technical_contact": 3,
                    "account_numbers": 2
                }
            }
        }

    def score_contract(self, parsed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score a parsed contract and identify missing critical fields.
        Returns comprehensive scoring with gap analysis.
        """
        total_score = 0
        max_score = 100
        category_scores = {}
        missing_fields = []
        found_fields = []
        
        # Score each category
        for category, config in self.field_weights.items():
            category_score = 0
            category_max = config["weight"]
            
            for field, field_weight in config["fields"].items():
                if self._field_exists(parsed_data, field):
                    category_score += field_weight
                    found_fields.append(field)
                else:
                    missing_fields.append(field)
            
            category_scores[category] = {
                "score": category_score,
                "max_score": category_max,
                "percentage": round((category_score / category_max) * 100, 2)
            }
            total_score += category_score
        
        # Calculate overall percentage
        overall_percentage = round((total_score / max_score) * 100, 2)
        
        # Identify critical missing fields
        critical_missing = self._identify_critical_missing(missing_fields)
        
        return {
            "overall_score": total_score,
            "max_score": max_score,
            "overall_percentage": overall_percentage,
            "category_scores": category_scores,
            "found_fields": found_fields,
            "missing_fields": missing_fields,
            "critical_missing": critical_missing,
            "gap_analysis": {
                "financial_gaps": self._analyze_financial_gaps(parsed_data),
                "party_gaps": self._analyze_party_gaps(parsed_data),
                "payment_gaps": self._analyze_payment_gaps(parsed_data),
                "sla_gaps": self._analyze_sla_gaps(parsed_data),
                "contact_gaps": self._analyze_contact_gaps(parsed_data)
            }
        }

    def _field_exists(self, data: Dict[str, Any], field_path: str) -> bool:
        """Check if a field exists in the parsed data."""
        if "." in field_path:
            # Handle nested fields like "financial_details.total_contract_value"
            parts = field_path.split(".")
            current = data
            for part in parts:
                if isinstance(current, dict) and part in current:
                    current = current[part]
                else:
                    return False
            return current is not None and current != ""
        else:
            return field_path in data and data[field_path] is not None and data[field_path] != ""

    def _identify_critical_missing(self, missing_fields: List[str]) -> List[str]:
        """Identify critical missing fields that significantly impact the score."""
        critical_fields = [
            "total_contract_value",
            "customer_name", 
            "vendor_name",
            "payment_terms",
            "billing_contact"
        ]
        return [field for field in missing_fields if field in critical_fields]

    def _analyze_financial_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze gaps in financial information."""
        gaps = {
            "missing_total_value": not self._field_exists(data, "financial_details.total_contract_value"),
            "missing_line_items": not self._field_exists(data, "financial_details.line_items"),
            "missing_currency": not self._field_exists(data, "financial_details.currency"),
            "missing_tax_info": not self._field_exists(data, "financial_details.tax_amount"),
            "revenue_classification": self._classify_revenue_type(data)
        }
        return gaps

    def _analyze_party_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze gaps in party identification."""
        gaps = {
            "missing_customer": not self._field_exists(data, "parties") or not any(p.get("type") == "customer" for p in data.get("parties", [])),
            "missing_vendor": not self._field_exists(data, "parties") or not any(p.get("type") == "vendor" for p in data.get("parties", [])),
            "missing_legal_entities": not self._field_exists(data, "parties") or not any(p.get("legal_entity") for p in data.get("parties", [])),
            "missing_signatories": not self._field_exists(data, "parties") or not any(p.get("authorized_signatories") for p in data.get("parties", []))
        }
        return gaps

    def _analyze_payment_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze gaps in payment structure."""
        gaps = {
            "missing_payment_terms": not self._field_exists(data, "payment_structure.payment_terms"),
            "missing_payment_schedule": not self._field_exists(data, "payment_structure.payment_schedule"),
            "missing_due_dates": not self._field_exists(data, "payment_structure.due_dates"),
            "payment_terms_clarity": self._assess_payment_terms_clarity(data)
        }
        return gaps

    def _analyze_sla_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze gaps in service level agreements."""
        gaps = {
            "missing_performance_metrics": not self._field_exists(data, "service_level_agreement.performance_metrics"),
            "missing_penalty_clauses": not self._field_exists(data, "service_level_agreement.penalty_clauses"),
            "missing_support_terms": not self._field_exists(data, "service_level_agreement.support_terms"),
            "sla_completeness": self._assess_sla_completeness(data)
        }
        return gaps

    def _analyze_contact_gaps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze gaps in contact information."""
        gaps = {
            "missing_billing_contact": not self._field_exists(data, "account_info.contact_info.billing"),
            "missing_technical_contact": not self._field_exists(data, "account_info.contact_info.technical"),
            "missing_account_numbers": not self._field_exists(data, "account_info.account_number"),
            "contact_completeness": self._assess_contact_completeness(data)
        }
        return gaps

    def _classify_revenue_type(self, data: Dict[str, Any]) -> str:
        """Classify the revenue type (recurring, one-time, or both)."""
        revenue_data = data.get("revenue_classification", {})
        
        if revenue_data.get("payment_type"):
            return revenue_data["payment_type"]
        
        # Try to infer from other data
        if data.get("financial_details", {}).get("line_items"):
            # Check if there are recurring elements
            return "recurring"  # Default assumption for SaaS contracts
        return "unknown"

    def _assess_payment_terms_clarity(self, data: Dict[str, Any]) -> str:
        """Assess the clarity of payment terms."""
        payment_data = data.get("payment_structure", {})
        
        if not payment_data.get("payment_terms"):
            return "missing"
        
        terms = payment_data["payment_terms"].lower()
        if any(word in terms for word in ["net 30", "net 60", "net 90"]):
            return "clear"
        elif any(word in terms for word in ["upon receipt", "immediate", "advance"]):
            return "clear"
        else:
            return "unclear"

    def _assess_sla_completeness(self, data: Dict[str, Any]) -> str:
        """Assess the completeness of SLA information."""
        sla_data = data.get("service_level_agreement", {})
        
        if not sla_data:
            return "missing"
        
        completeness_score = 0
        if sla_data.get("performance_metrics"):
            completeness_score += 1
        if sla_data.get("penalty_clauses"):
            completeness_score += 1
        if sla_data.get("support_terms"):
            completeness_score += 1
        
        if completeness_score == 0:
            return "missing"
        elif completeness_score == 1:
            return "partial"
        elif completeness_score == 2:
            return "mostly_complete"
        else:
            return "complete"

    def _assess_contact_completeness(self, data: Dict[str, Any]) -> str:
        """Assess the completeness of contact information."""
        account_data = data.get("account_info", {})
        
        if not account_data:
            return "missing"
        
        completeness_score = 0
        if account_data.get("contact_info", {}).get("billing"):
            completeness_score += 1
        if account_data.get("contact_info", {}).get("technical"):
            completeness_score += 1
        if account_data.get("account_number"):
            completeness_score += 1
        
        if completeness_score == 0:
            return "missing"
        elif completeness_score == 1:
            return "partial"
        elif completeness_score == 2:
            return "mostly_complete"
        else:
            return "complete"