import fitz  # PyMuPDF
import spacy
import re
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from app.schemas.contract import (
    PartyInfo, AccountInfo, LineItem, FinancialDetails,
    PaymentStructure, RevenueClassification, ServiceLevelAgreement
)

class ContractParserService:
    """
    Comprehensive contract parser that extracts all required fields as per README requirements.
    Uses NLP and regex patterns to extract structured data from contract PDFs.
    """

    def __init__(self):
        # Load English language model for NLP
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            # If model not available, create a basic one
            self.nlp = None
            print("Warning: spaCy model not available. Using basic parsing.")

    def parse_contract(self, pdf_path: str, contract_id: str) -> Dict[str, Any]:
        """
        Parse a contract PDF and extract all required information.
        Returns structured data with confidence scores.
        """
        try:
            # Extract text from PDF
            text = self._extract_text_from_pdf(pdf_path)
            
            # Parse different sections
            parties = self._extract_parties(text)
            account_info = self._extract_account_info(text)
            financial_details = self._extract_financial_details(text)
            payment_structure = self._extract_payment_structure(text)
            revenue_classification = self._extract_revenue_classification(text)
            service_level_agreement = self._extract_sla(text)
            
            # Extract metadata
            metadata = self._extract_metadata(text)
            
            # Combine all extracted data
            parsed_data = {
                "contract_id": contract_id,
                "raw_text": text[:1000],  # Store first 1000 chars for reference
                "parties": parties,
                "account_info": account_info,
                "financial_details": financial_details,
                "payment_structure": payment_structure,
                "revenue_classification": revenue_classification,
                "service_level_agreement": service_level_agreement,
                **metadata
            }
            
            return parsed_data
            
        except Exception as e:
            print(f"Error parsing contract {contract_id}: {str(e)}")
            return {
                "contract_id": contract_id,
                "error": str(e),
                "status": "failed"
            }

    def _extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF."""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text("text")
            doc.close()
            return text
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
            return ""

    def _extract_parties(self, text: str) -> List[PartyInfo]:
        """Extract contract parties using NLP and regex."""
        parties = []
        
        if self.nlp:
            # Use NLP to identify organizations and persons
            doc = self.nlp(text)
            orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG"]
            persons = [ent.text for ent in doc.ents if ent.label_ == "PERSON"]
            
            # Add organizations as potential parties
            for org in orgs[:5]:  # Limit to first 5 organizations
                if len(org) > 3:  # Filter out very short names
                    parties.append(PartyInfo(
                        name=org,
                        type="vendor" if "vendor" in org.lower() else "customer",
                        legal_entity=org,
                        authorized_signatories=[],
                        roles=[],
                        contact_info={}
                    ))
        else:
            # Fallback to regex patterns
            party_patterns = [
                r"(?:customer|client|buyer)[:\s]+([^\n\r,]+)",
                r"(?:vendor|supplier|provider)[:\s]+([^\n\r,]+)",
                r"(?:company|corporation|inc|llc|ltd)[:\s]+([^\n\r,]+)"
            ]
            
            for pattern in party_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.strip()) > 3:
                        parties.append(PartyInfo(
                            name=match.strip(),
                            type="vendor" if "vendor" in pattern else "customer",
                            legal_entity=match.strip(),
                            authorized_signatories=[],
                            roles=[],
                            contact_info={}
                        ))
        
        return parties

    def _extract_account_info(self, text: str) -> Optional[AccountInfo]:
        """Extract account and billing information."""
        account_patterns = {
            "account_number": r"(?:account|acct|acc)[\s#:]+([A-Z0-9\-]+)",
            "billing_address": r"(?:billing|invoice)[\s]*(?:address|addr)[:\s]+([^\n\r]+)",
            "contact_email": r"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})",
            "contact_phone": r"(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})"
        }
        
        account_data = {}
        for field, pattern in account_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if field == "contact_phone":
                    account_data[field] = f"({match.group(1)}) {match.group(2)}-{match.group(3)}"
                else:
                    account_data[field] = match.group(1).strip()
        
        if account_data:
            return AccountInfo(
                account_number=account_data.get("account_number"),
                billing_details={"address": account_data.get("billing_address", "")},
                references=[],
                contact_info={
                    "email": account_data.get("contact_email", ""),
                    "phone": account_data.get("contact_phone", "")
                }
            )
        return None

    def _extract_financial_details(self, text: str) -> Optional[FinancialDetails]:
        """Extract financial information including line items and totals."""
        # Extract currency amounts
        currency_patterns = [
            r"\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)",  # $1,234.56 or 1,234.56
            r"(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:USD|EUR|GBP|CAD)",  # 1,234.56 USD
        ]
        
        amounts = []
        for pattern in currency_patterns:
            matches = re.findall(pattern, text)
            amounts.extend([float(match.replace(',', '')) for match in matches])
        
        # Extract total contract value
        total_value = None
        total_patterns = [
            r"(?:total|sum|amount)[\s]*(?:contract|value|cost)[:\s]*\$?([\d,\.]+)",
            r"(?:contract|agreement)[\s]*(?:value|amount)[:\s]*\$?([\d,\.]+)",
            r"\$?([\d,\.]+)[\s]*(?:total|sum|amount)"
        ]
        
        for pattern in total_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    total_value = float(match.group(1).replace(',', ''))
                    break
                except ValueError:
                    continue
        
        # Extract line items (simplified)
        line_items = []
        line_item_patterns = [
            r"([A-Za-z\s]+)[\s]*\$?([\d,\.]+)",
            r"([A-Za-z\s]+)[\s]*([\d]+)[\s]*@[\s]*\$?([\d,\.]+)"
        ]
        
        for pattern in line_item_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if len(match[0].strip()) > 3:  # Filter out very short descriptions
                    if len(match) == 2:
                        line_items.append(LineItem(
                            description=match[0].strip(),
                            total_price=float(match[1].replace(',', '')) if match[1] else None
                        ))
                    elif len(match) == 3:
                        line_items.append(LineItem(
                            description=match[0].strip(),
                            quantity=float(match[1]) if match[1] else None,
                            unit_price=float(match[2].replace(',', '')) if match[2] else None
                        ))
        
        # Determine currency
        currency = "USD"  # Default
        if re.search(r"EUR|€", text):
            currency = "EUR"
        elif re.search(r"GBP|£", text):
            currency = "GBP"
        elif re.search(r"CAD", text):
            currency = "CAD"
        
        return FinancialDetails(
            line_items=line_items,
            total_contract_value=total_value,
            currency=currency,
            tax_amount=None,  # Could be enhanced with tax extraction
            additional_fees=[]
        )

    def _extract_payment_structure(self, text: str) -> Optional[PaymentStructure]:
        """Extract payment terms and structure."""
        # Extract payment terms
        payment_terms = None
        payment_patterns = [
            r"(?:payment|pay)[\s]*(?:terms|schedule)[:\s]+([^\n\r]+)",
            r"(?:net|due)[\s]*(\d+)[\s]*(?:days|day)",
            r"(?:payment|pay)[\s]*(\w+)[\s]*(?:upon|on|at)"
        ]
        
        for pattern in payment_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                payment_terms = match.group(1).strip()
                break
        
        # Extract due dates
        due_dates = []
        date_patterns = [
            r"(?:due|payment)[\s]*(?:date|on)[:\s]+([^\w\s]+)",
            r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            r"(\w+\s+\d{1,2},?\s+\d{4})"
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    # Try to parse the date
                    if "/" in match or "-" in match:
                        due_dates.append(datetime.strptime(match, "%m/%d/%Y"))
                    else:
                        due_dates.append(datetime.strptime(match, "%B %d, %Y"))
                except ValueError:
                    continue
        
        # Extract payment methods
        payment_methods = []
        method_patterns = [
            r"(?:payment|pay)[\s]*(?:method|via)[:\s]+([^\n\r,]+)",
            r"(?:check|wire|ach|credit|debit)[\s]*(?:transfer|card|payment)"
        ]
        
        for pattern in method_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            payment_methods.extend([match.strip() for match in matches])
        
        return PaymentStructure(
            payment_terms=payment_terms,
            payment_schedule=[],
            due_dates=due_dates,
            payment_methods=payment_methods,
            banking_details={}
        )

    def _extract_revenue_classification(self, text: str) -> RevenueClassification:
        """Classify revenue type and extract subscription details."""
        text_lower = text.lower()
        
        # Determine payment type
        if any(word in text_lower for word in ["subscription", "monthly", "annual", "recurring"]):
            payment_type = "recurring"
        elif any(word in text_lower for word in ["one-time", "single", "lump"]):
            payment_type = "one_time"
        else:
            payment_type = "both"  # Default assumption
        
        # Extract billing cycle
        billing_cycle = None
        if "monthly" in text_lower:
            billing_cycle = "monthly"
        elif "annual" in text_lower or "yearly" in text_lower:
            billing_cycle = "annual"
        elif "quarterly" in text_lower:
            billing_cycle = "quarterly"
        
        # Extract renewal terms
        renewal_terms = None
        renewal_patterns = [
            r"(?:renewal|renew)[\s]*(?:terms|clause)[:\s]+([^\n\r]+)",
            r"(?:auto|automatic)[\s]*(?:renewal|renew)[\s]*([^\n\r]+)"
        ]
        
        for pattern in renewal_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                renewal_terms = match.group(1).strip()
                break
        
        # Determine auto-renewal
        auto_renewal = "auto" in text_lower and "renew" in text_lower
        
        return RevenueClassification(
            payment_type=payment_type,
            subscription_model="subscription" if payment_type == "recurring" else None,
            billing_cycle=billing_cycle,
            renewal_terms=renewal_terms,
            auto_renewal=auto_renewal
        )

    def _extract_sla(self, text: str) -> Optional[ServiceLevelAgreement]:
        """Extract service level agreement information."""
        text_lower = text.lower()
        
        # Extract performance metrics
        performance_metrics = []
        metric_patterns = [
            r"(?:uptime|availability)[\s]*([0-9.]+%)",
            r"(?:response|resolution)[\s]*(?:time|within)[\s]*([0-9]+\s*(?:hours|days|minutes))",
            r"(?:sla|service)[\s]*(?:level|target)[:\s]+([^\n\r]+)"
        ]
        
        for pattern in metric_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            performance_metrics.extend([match.strip() for match in matches])
        
        # Extract penalty clauses
        penalty_clauses = []
        penalty_patterns = [
            r"(?:penalty|fine|charge)[\s]*([^\n\r]+)",
            r"(?:breach|violation)[\s]*(?:of|in)[\s]*([^\n\r]+)"
        ]
        
        for pattern in penalty_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            penalty_clauses.extend([match.strip() for match in matches])
        
        # Extract support terms
        support_terms = None
        support_patterns = [
            r"(?:support|maintenance)[\s]*(?:terms|hours)[:\s]+([^\n\r]+)",
            r"(?:24/7|24x7|business hours)[\s]*([^\n\r]+)"
        ]
        
        for pattern in support_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                support_terms = match.group(1).strip()
                break
        
        if performance_metrics or penalty_clauses or support_terms:
            return ServiceLevelAgreement(
                performance_metrics=performance_metrics,
                benchmarks={},
                penalty_clauses=penalty_clauses,
                remedies=[],
                support_terms=support_terms,
                maintenance_terms=None
            )
        return None

    def _extract_metadata(self, text: str) -> Dict[str, Any]:
        """Extract contract metadata."""
        metadata = {}
        
        # Extract effective date
        date_patterns = [
            r"(?:effective|start)[\s]*(?:date|from)[:\s]+([^\n\r]+)",
            r"(?:contract|agreement)[\s]*(?:date|signed)[:\s]+([^\n\r]+)"
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata["effective_date"] = match.group(1).strip()
                break
        
        # Extract contract term
        term_patterns = [
            r"(?:term|duration)[\s]*(?:of|for)[\s]*([^\n\r]+)",
            r"(?:contract|agreement)[\s]*(?:term|duration)[:\s]+([^\n\r]+)"
        ]
        
        for pattern in term_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata["contract_term"] = match.group(1).strip()
                break
        
        # Extract governing law
        law_patterns = [
            r"(?:governing|applicable)[\s]*(?:law|jurisdiction)[:\s]+([^\n\r]+)",
            r"(?:law|jurisdiction)[\s]*(?:of|in)[\s]*([^\n\r]+)"
        ]
        
        for pattern in law_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                metadata["governing_law"] = match.group(1).strip()
                break
        
        return metadata
