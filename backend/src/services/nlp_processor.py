from typing import Dict, List, Any, Optional
import re
from enum import Enum
from datetime import datetime, timedelta


class QueryType(Enum):
    ACCOUNTS_PAYABLE = "accounts_payable"
    ACCOUNTS_RECEIVABLE = "accounts_receivable"
    INVOICES = "invoices"
    CONTACTS = "contacts"
    ACCOUNT_BALANCE = "account_balance"
    CREATE_INVOICE = "create_invoice"
    ORGANISATION_INFO = "organisation_info"
    REPORT = "report"
    UNKNOWN = "unknown"


class NLPProcessorService:
    """
    Service for processing natural language queries and generating appropriate responses
    Implements FR-003: System MUST process natural language and generate appropriate responses using AI-powered technology
    """
    
    def __init__(self):
        # Define keywords that map to different query types
        self.query_keywords = {
            QueryType.ACCOUNTS_PAYABLE: [
                "accounts payable", "what do we owe", "bills to pay", "money we owe", 
                "outstanding payments", "payables", "creditors", "owe", "debt"
            ],
            QueryType.ACCOUNTS_RECEIVABLE: [
                "accounts receivable", "what we're owed", "money owed to us", 
                "receivables", "debtors", "owed", "customers owe"
            ],
            QueryType.INVOICES: [
                "invoices", "send invoice", "create invoice", "generate invoice", 
                "invoice", "bills", "bill", "send bills"
            ],
            QueryType.CONTACTS: [
                "contacts", "customers", "suppliers", "client", "vendor", 
                "customer list", "supplier list", "contact list"
            ],
            QueryType.ACCOUNT_BALANCE: [
                "balance", "account balance", "how much money", "funds", "cash", 
                "money in account", "available funds"
            ],
            QueryType.CREATE_INVOICE: [
                "create invoice", "make invoice", "generate invoice", "new invoice", 
                "send invoice", "raise invoice", "produce invoice"
            ],
            QueryType.ORGANISATION_INFO: [
                "company info", "organisation info", "business info", "company details", 
                "organisation details", "business details", "company"
            ],
            QueryType.REPORT: [
                "report", "financial report", "profit and loss", "balance sheet", 
                "reporting", "statements", "statement"
            ]
        }
        
        # Define common entities that might be extracted from queries
        self.entity_patterns = {
            "amount": r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?|\b\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s*(?:dollars|usd|aud|eur|gbp)\b",
            "date": r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b\d{4}[/-]\d{1,2}[/-]\d{1,2}\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}(?:st|nd|rd|th)?\s*,?\s*\d{4}\b",
            "customer": r"(?:to|for|from)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            "invoice_number": r"\b(?:INV|INVOICE|BILL)[-]?\s*[\d]+\b"
        }
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Process a natural language query and determine the appropriate action
        Implements FR-003: process natural language and generate appropriate responses
        """
        # Normalize the query
        normalized_query = self._normalize_query(user_query)
        
        # Determine query type
        query_type = self._determine_query_type(normalized_query)
        
        # Extract entities
        entities = self._extract_entities(user_query)
        
        # Generate a response structure
        response = {
            "query_type": query_type.value,
            "original_query": user_query,
            "normalized_query": normalized_query,
            "entities": entities,
            "needs_xero_api": self._query_needs_xero_api(query_type),
            "action_required": self._get_action_for_query_type(query_type, entities)
        }
        
        return response
    
    def _normalize_query(self, query: str) -> str:
        """
        Normalize the query by converting to lowercase and removing extra whitespace
        """
        return re.sub(r'\s+', ' ', query.lower().strip())
    
    def _determine_query_type(self, query: str) -> QueryType:
        """
        Determine the type of query based on keywords
        """
        query_lower = query.lower()
        
        # Check each query type for matching keywords
        for query_type, keywords in self.query_keywords.items():
            for keyword in keywords:
                if keyword.lower() in query_lower:
                    return query_type
        
        # If no specific keyword matches, return unknown
        return QueryType.UNKNOWN
    
    def _extract_entities(self, query: str) -> Dict[str, Any]:
        """
        Extract entities like amounts, dates, customer names from the query
        """
        entities = {}
        
        # Extract amounts
        amount_matches = re.findall(self.entity_patterns["amount"], query, re.IGNORECASE)
        if amount_matches:
            entities["amounts"] = amount_matches
        
        # Extract dates
        date_matches = re.findall(self.entity_patterns["date"], query, re.IGNORECASE)
        if date_matches:
            entities["dates"] = date_matches
        
        # Extract customer names (simple pattern)
        customer_matches = re.findall(self.entity_patterns["customer"], query, re.IGNORECASE)
        if customer_matches:
            entities["customers"] = customer_matches
        
        # Extract invoice numbers
        invoice_matches = re.findall(self.entity_patterns["invoice_number"], query, re.IGNORECASE)
        if invoice_matches:
            entities["invoice_numbers"] = invoice_matches
        
        return entities
    
    def _query_needs_xero_api(self, query_type: QueryType) -> bool:
        """
        Determine if the query type requires calling the Xero API
        """
        xero_needed_types = [
            QueryType.ACCOUNTS_PAYABLE,
            QueryType.ACCOUNTS_RECEIVABLE,
            QueryType.INVOICES,
            QueryType.CONTACTS,
            QueryType.ACCOUNT_BALANCE,
            QueryType.CREATE_INVOICE,
            QueryType.ORGANISATION_INFO,
            QueryType.REPORT
        ]
        
        return query_type in xero_needed_types
    
    def _get_action_for_query_type(self, query_type: QueryType, entities: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get the specific action needed for the query type
        """
        action = {
            "type": query_type.value,
            "parameters": {},
            "method": self._get_xero_method(query_type)
        }
        
        if query_type == QueryType.ACCOUNTS_PAYABLE:
            action["parameters"] = {"type": "CURRLIAB"}  # Current liabilities
        elif query_type == QueryType.ACCOUNTS_RECEIVABLE:
            action["parameters"] = {"type": "CURRENT"}   # Current assets
        elif query_type == QueryType.INVOICES:
            status = "AUTHORISED"  # Default to authorized invoices
            if "draft" in entities.get("status", []):
                status = "DRAFT"
            action["parameters"] = {"status": status}
        elif query_type == QueryType.CREATE_INVOICE:
            # Extract customer and amount information if available
            action["parameters"] = {
                "type": "ACCREC",  # Accounts Receivable
            }
            if "customers" in entities and entities["customers"]:
                action["parameters"]["customer"] = entities["customers"][0]
            if "amounts" in entities and entities["amounts"]:
                action["parameters"]["amount"] = entities["amounts"][0]
        elif query_type == QueryType.CONTACTS:
            action["parameters"] = {}
        elif query_type == QueryType.ORGANISATION_INFO:
            action["parameters"] = {}
        elif query_type == QueryType.REPORT:
            report_type = entities.get("report_type", "profit_and_loss")
            action["parameters"] = {"report_type": report_type}
        
        return action
    
    def _get_xero_method(self, query_type: QueryType) -> Optional[str]:
        """
        Map query types to Xero API methods
        """
        method_mapping = {
            QueryType.ACCOUNTS_PAYABLE: "getAccountsPayable",
            QueryType.ACCOUNTS_RECEIVABLE: "getAccountsReceivable", 
            QueryType.INVOICES: "getInvoices",
            QueryType.CONTACTS: "getContacts",
            QueryType.ACCOUNT_BALANCE: "getAccountBalance",
            QueryType.CREATE_INVOICE: "createInvoice",
            QueryType.ORGANISATION_INFO: "getOrganisationInfo",
            QueryType.REPORT: "getReport"
        }
        
        return method_mapping.get(query_type)
    
    def generate_response(self, query_result: Dict[str, Any], query_type: QueryType) -> str:
        """
        Generate a natural language response based on the query result
        Implements FR-003: generate appropriate responses
        """
        if query_result is None:
            return "I couldn't retrieve the requested information. Please try again later."
        
        if query_type == QueryType.ACCOUNTS_PAYABLE:
            amount = query_result.get("total", 0)
            return f"Your accounts payable total is ${amount:,.2f}. This represents money you currently owe to suppliers and vendors."
        
        elif query_type == QueryType.ACCOUNTS_RECEIVABLE:
            amount = query_result.get("total", 0)
            return f"Your accounts receivable total is ${amount:,.2f}. This represents money that customers currently owe you."
        
        elif query_type == QueryType.INVOICES:
            invoices = query_result.get("invoices", [])
            count = len(invoices)
            if count == 0:
                return "You don't have any invoices matching that criteria."
            elif count == 1:
                invoice = invoices[0]
                return f"You have 1 invoice with number {invoice.get('invoice_number', 'N/A')} for ${invoice.get('total', 0):,.2f}."
            else:
                return f"You have {count} invoices. The most recent one is for ${invoices[0].get('total', 0):,.2f} with number {invoices[0].get('invoice_number', 'N/A')}."
        
        elif query_type == QueryType.CONTACTS:
            contacts = query_result.get("contacts", [])
            count = len(contacts)
            return f"You have {count} contacts in your Xero account."
        
        elif query_type == QueryType.CREATE_INVOICE:
            if query_result.get("status") == "CREATED":
                return f"Your invoice has been created successfully. Invoice number: {query_result.get('invoice_number', 'N/A')}."
            else:
                return "There was an issue creating your invoice. Please check the details and try again."
        
        elif query_type == QueryType.ORGANISATION_INFO:
            org_name = query_result.get("name", "your organization")
            return f"Information about {org_name}: Xero version {query_result.get('version', 'N/A')}, based in {query_result.get('country_code', 'N/A')}."
        
        else:
            return "I've processed your request and retrieved the information. Is there anything specific you'd like to know about it?"
    
    def is_question(self, query: str) -> bool:
        """
        Determine if a query is a question (starts with WH words or "how")
        """
        question_starters = [
            "what", "who", "when", "where", "why", "how", "which", "whose", "whom",
            "is", "are", "was", "were", "do", "does", "did", "can", "could", 
            "will", "would", "should", "have", "has", "had", "may", "might"
        ]
        
        query_lower = query.lower().strip()
        first_word = query_lower.split()[0] if query_lower.split() else ""
        
        return first_word in question_starters


# Global instance of the NLP processor service
nlp_processor_service = NLPProcessorService()