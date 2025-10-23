"""
Parser for Discover credit card statements.
"""

from typing import Optional
import re
from .base_parser import StatementParser
from .utils import extract_date, extract_amount, extract_card_last4, extract_date_range


class DiscoverParser(StatementParser):
    """Parser specifically for Discover statements."""
    
    def __init__(self):
        super().__init__()
        self.issuer_name = "Discover"
    
    def extract_card_variant(self) -> Optional[str]:
        """
        Extract Discover card variant.
        """
        # Common Discover card variants
        patterns = [
            r'Discover\s+it\s+([\w\s]+Card)',
            r'Discover\s+(Cash\s+Back)',
            r'Discover\s+(Miles)',
            r'Discover\s+(Chrome)',
            r'(Discover\s+it[\w\s]*)',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            if 'discover' not in result.lower():
                return f"Discover {result.strip()}"
            return result.strip()
        
        # Look in header
        lines = self.cleaned_text.split('\n')[:15]
        for line in lines:
            if 'discover' in line.lower() and any(variant in line.lower() for variant in ['it', 'cash', 'miles', 'chrome']):
                return line.strip()
        
        return "Discover Card"
    
    def extract_card_last4(self) -> Optional[str]:
        """
        Extract last 4 digits of Discover card number.
        """
        # Discover-specific patterns
        patterns = [
            r'Account\s+(?:Number)?\s*[*X]{4}[-\s]?[*X]{4}[-\s]?[*X]{4}[-\s]?(\d{4})',
            r'Card\s+ending\s+in\s+(\d{4})',
            r'[*]{12}(\d{4})',
            r'Acct\s+[*X]{12}(\d{4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            digits = re.search(r'(\d{4})', result)
            if digits:
                return digits.group(1)
        
        return extract_card_last4(self.cleaned_text)
    
    def extract_billing_cycle(self) -> Optional[str]:
        """
        Extract billing cycle date range.
        """
        # Discover patterns for billing period
        keywords = [
            'Statement Period',
            'Billing Period',
            'Statement Closing Date',
            'Days in Billing Period'
        ]
        
        for keyword in keywords:
            line = self.find_line_with_keyword(keyword)
            if line:
                date_range = extract_date_range(line)
                if date_range:
                    return f"{date_range[0]} to {date_range[1]}"
                
                dates = re.findall(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', line)
                if len(dates) >= 2:
                    return f"{dates[0]} to {dates[1]}"
        
        # Look for date range
        date_range = extract_date_range(self.cleaned_text)
        if date_range:
            return f"{date_range[0]} to {date_range[1]}"
        
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date.
        """
        # Discover patterns for due date
        patterns = [
            r'Payment\s+Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Pay\s+by\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            date = extract_date(result)
            if date:
                return date
        
        # Look for payment due
        line = self.find_line_with_keyword('Payment Due')
        if line:
            date = extract_date(line)
            if date:
                return date
        
        return None
    
    def extract_total_balance(self) -> Optional[str]:
        """
        Extract total balance or amount due.
        """
        # Discover patterns for total balance
        patterns = [
            r'New\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Total\s+(?:Amount\s+)?Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Amount\s+Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Outstanding\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            amount = extract_amount(result)
            if amount:
                return f"${amount}"
        
        # Look for balance
        line = self.find_line_with_keyword('New Balance')
        if line:
            amount = extract_amount(line)
            if amount:
                return f"${amount}"
        
        return None
