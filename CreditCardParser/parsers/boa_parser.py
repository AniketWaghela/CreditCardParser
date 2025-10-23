"""
Parser for Bank of America credit card statements.
"""

from typing import Optional
import re
from .base_parser import StatementParser
from .utils import extract_date, extract_amount, extract_card_last4, extract_date_range


class BOAParser(StatementParser):
    """Parser specifically for Bank of America statements."""
    
    def __init__(self):
        super().__init__()
        self.issuer_name = "Bank of America"
    
    def extract_card_variant(self) -> Optional[str]:
        """
        Extract Bank of America card variant.
        """
        # Common BoA card variants
        patterns = [
            r'((?:Premium\s+Rewards|Travel\s+Rewards|Cash\s+Rewards|Unlimited\s+Cash)\s+(?:Credit\s+)?Card)',
            r'Bank\s+of\s+America\s+([\w\s]+(?:Rewards|Cash|Travel)[\w\s]*)',
            r'(Customized\s+Cash\s+Rewards)',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            if 'bank of america' not in result.lower():
                return f"Bank of America {result.strip()}"
            return result.strip()
        
        # Look in header
        lines = self.cleaned_text.split('\n')[:15]
        for line in lines:
            if any(variant in line.lower() for variant in ['rewards', 'cash', 'travel', 'premium']):
                if len(line.split()) <= 8:
                    return line.strip()
        
        return "Bank of America Credit Card"
    
    def extract_card_last4(self) -> Optional[str]:
        """
        Extract last 4 digits of BoA card number.
        """
        # BoA-specific patterns - they often just show the last 4 digits directly
        patterns = [
            r'Account\s+number\s+ending\s+in\s*[:–-]?\s*(\d{4})',
            r'ending\s+in\s*[:–-]?\s*(\d{4})',
            r'Account\s+[*X]{4}[-\s]?[*X]{4}[-\s]?[*X]{4}[-\s]?(\d{4})',
            r'[*]{12}(\d{4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            digits = re.search(r'(\d{4})', result)
            if digits:
                return digits.group(1)
        
        # Look for standalone 4 digits after "ending in" keyword
        line = self.find_line_with_keyword('ending in')
        if line:
            digits = re.search(r'\b(\d{4})\b', line)
            if digits:
                return digits.group(1)
        
        return extract_card_last4(self.cleaned_text)
    
    def extract_billing_cycle(self) -> Optional[str]:
        """
        Extract billing cycle date range.
        """
        # BoA patterns for billing period
        keywords = [
            'Statement Period',
            'Billing Period',
            'Statement Closing Date',
            'Account Summary'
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
        
        # Look for specific BoA pattern
        pattern = r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s+through\s+(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        match = self.search_pattern(pattern)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date.
        """
        # BoA patterns for due date
        patterns = [
            r'Payment\s+Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Payment\s+due\s+by\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            date = extract_date(result)
            if date:
                return date
        
        # Look for due date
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
        # BoA patterns for total balance
        patterns = [
            r'New\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Total\s+(?:Amount\s+)?Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Amount\s+Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Balance\s+Subject\s+to\s+Interest\s+Rate\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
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
