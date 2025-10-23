"""
Parser for Chase credit card statements.
"""

from typing import Optional
import re
from .base_parser import StatementParser
from .utils import extract_date, extract_amount, extract_card_last4, extract_date_range


class ChaseParser(StatementParser):
    """Parser specifically for Chase bank statements."""
    
    def __init__(self):
        super().__init__()
        self.issuer_name = "Chase"
    
    def extract_card_variant(self) -> Optional[str]:
        """
        Extract Chase card variant (e.g., Sapphire, Freedom, etc.)
        """
        # Common Chase card variants
        patterns = [
            r'Chase\s+(Sapphire\s+(?:Preferred|Reserve))',
            r'Chase\s+(Freedom\s+(?:Unlimited|Flex)?)',
            r'Chase\s+(Slate)',
            r'((?:Sapphire|Freedom|Slate)[\w\s]*)',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            # Add "Chase" prefix if not present
            if 'chase' not in result.lower():
                return f"Chase {result.strip()}"
            return result.strip()
        
        # Look for card name in header
        lines = self.cleaned_text.split('\n')[:15]
        for line in lines:
            if any(variant in line.lower() for variant in ['sapphire', 'freedom', 'slate', 'amazon']):
                return line.strip()
        
        return "Chase Credit Card"
    
    def extract_card_last4(self) -> Optional[str]:
        """
        Extract last 4 digits of Chase card number.
        """
        # Chase-specific patterns
        patterns = [
            r'Account\s+(?:Number|ending in)\s*[*X]{4}[-\s]?[*X]{4}[-\s]?[*X]{4}[-\s]?(\d{4})',
            r'Card\s+ending\s+in\s+(\d{4})',
            r'[*]{12}(\d{4})',
            r'Account\s+[*X]{12}(\d{4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            digits = re.search(r'(\d{4})', result)
            if digits:
                return digits.group(1)
        
        # Use utility function
        return extract_card_last4(self.cleaned_text)
    
    def extract_billing_cycle(self) -> Optional[str]:
        """
        Extract billing cycle date range.
        """
        # Chase patterns for billing period
        keywords = [
            'Statement Period',
            'Billing Period',
            'Opening/Closing Date',
            'Statement Date'
        ]
        
        for keyword in keywords:
            line = self.find_line_with_keyword(keyword)
            if line:
                date_range = extract_date_range(line)
                if date_range:
                    return f"{date_range[0]} to {date_range[1]}"
                
                # Try to extract two dates from the line
                dates = re.findall(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', line)
                if len(dates) >= 2:
                    return f"{dates[0]} to {dates[1]}"
        
        # Look for "Opening/Closing Date" pattern specific to Chase
        pattern = r'Opening.+?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}).+?Closing.+?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
        match = self.search_pattern(pattern)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date.
        """
        # Chase patterns for due date
        patterns = [
            r'Payment\s+Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Due\s+(?:Date|By)\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Pay\s+By\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            date = extract_date(result)
            if date:
                return date
        
        # Look in account summary section
        line = self.find_line_with_keyword('Payment Due Date')
        if line:
            date = extract_date(line)
            if date:
                return date
        
        return None
    
    def extract_total_balance(self) -> Optional[str]:
        """
        Extract total balance or amount due.
        """
        # Chase patterns for total balance
        patterns = [
            r'New\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Total\s+(?:Amount\s+)?Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Amount\s+Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            amount = extract_amount(result)
            if amount:
                return f"${amount}"
        
        # Look for balance in account summary
        line = self.find_line_with_keyword('New Balance')
        if line:
            amount = extract_amount(line)
            if amount:
                return f"${amount}"
        
        return None
