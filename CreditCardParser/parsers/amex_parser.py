"""
Parser for American Express credit card statements.
"""

from typing import Optional
import re
from .base_parser import StatementParser
from .utils import extract_date, extract_amount, extract_card_last4, extract_date_range


class AmexParser(StatementParser):
    """Parser specifically for American Express statements."""
    
    def __init__(self):
        super().__init__()
        self.issuer_name = "American Express"
    
    def extract_card_variant(self) -> Optional[str]:
        """
        Extract Amex card variant (e.g., Gold Card, Platinum Card, etc.)
        """
        # Common Amex card variants
        patterns = [
            r'((?:Gold|Platinum|Blue|Green|Delta SkyMiles|Hilton Honors|Marriott Bonvoy)\s+(?:Card|Credit Card))',
            r'American Express\s+([\w\s]+(?:Card|Charge))',
            r'(The (?:Gold|Platinum|Blue|Green) Card)',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            return result.strip()
        
        # Fallback: look for card name in first few lines
        lines = self.cleaned_text.split('\n')[:10]
        for line in lines:
            if 'card' in line.lower() and len(line.split()) <= 6:
                if any(variant in line.lower() for variant in ['gold', 'platinum', 'blue', 'green', 'delta', 'hilton']):
                    return line.strip()
        
        return "American Express Card"
    
    def extract_card_last4(self) -> Optional[str]:
        """
        Extract last 4 digits of Amex card number.
        """
        # Amex-specific patterns - account number format
        patterns = [
            r'Account\s+Number\s*[:–-]?\s*[*X]{5}[-\s]?[*X]{5}[-\s]?(\d{5})',  # XXXXX-XXXXX-12345
            r'Account\s+Number\s*[:–-]?\s*[*X]+[-\s]?(\d{5})',
            r'[*X]{5}[-\s]?[*X]{5}[-\s]?(\d{5})',
            r'Account\s+(?:Number|#|Ending)?\s*[*X]{4,15}[-\s]?(\d{4,5})',
            r'Card\s+(?:Number|#|Ending)?\s*[*X]{4,15}[-\s]?(\d{4,5})',
            r'[*X]{11}(\d{4})',  # Amex is 15 digits
            r'ending\s+(?:in\s+)?(\d{4,5})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            # Extract just the digits if there's more
            digits = re.search(r'(\d{4,5})$', result)
            if digits:
                # Return last 4 digits
                return digits.group(1)[-4:]
        
        # Use utility function as fallback
        last4 = extract_card_last4(self.cleaned_text)
        if last4:
            return last4[-4:]  # Ensure only last 4 digits
        
        return None
    
    def extract_billing_cycle(self) -> Optional[str]:
        """
        Extract billing cycle date range.
        """
        # Amex patterns for billing period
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
                
                # Try to extract single dates
                dates = re.findall(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', line)
                if len(dates) >= 2:
                    return f"{dates[0]} to {dates[1]}"
        
        # Look for date range anywhere in the text
        date_range = extract_date_range(self.cleaned_text)
        if date_range:
            return f"{date_range[0]} to {date_range[1]}"
        
        return None
    
    def extract_payment_due_date(self) -> Optional[str]:
        """
        Extract payment due date.
        """
        # Amex patterns for due date
        patterns = [
            r'Payment\s+Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Due\s+Date\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            r'Please\s+Pay\s+By\s*[:–-]?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            date = extract_date(result)
            if date:
                return date
        
        # Look in lines containing "due"
        lines = self.cleaned_text.split('\n')
        for line in lines:
            if 'due' in line.lower() and 'date' in line.lower():
                date = extract_date(line)
                if date:
                    return date
        
        return None
    
    def extract_total_balance(self) -> Optional[str]:
        """
        Extract total balance or amount due.
        """
        # Amex patterns for total balance
        patterns = [
            r'New\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Total\s+(?:Amount\s+)?Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Amount\s+Due\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
            r'Total\s+Balance\s*[:–-]?\s*\$?\s*([\d,]+\.\d{2})',
        ]
        
        result = self.search_multiple_patterns(patterns)
        if result:
            amount = extract_amount(result)
            if amount:
                return f"${amount}"
        
        # Look for "New Balance" section
        line = self.find_line_with_keyword('New Balance')
        if line:
            amount = extract_amount(line)
            if amount:
                return f"${amount}"
        
        return None
