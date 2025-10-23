"""
Base parser class for credit card statements.
All issuer-specific parsers inherit from this class.
"""

from abc import ABC, abstractmethod
from typing import Dict, Optional, Any, List
import re
import pandas as pd
from .utils import (
    normalize_text,
    find_after,
    extract_date,
    extract_amount,
    extract_card_last4,
    extract_date_range,
    clean_text
)


class StatementData:
    """Data class to hold extracted statement information."""
    
    def __init__(self):
        self.card_variant: Optional[str] = None
        self.card_last4: Optional[str] = None
        self.billing_cycle: Optional[str] = None
        self.payment_due_date: Optional[str] = None
        self.total_balance: Optional[str] = None
        self.issuer: Optional[str] = None
        self.transactions: List[Dict[str, str]] = []
        self.raw_text: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for easy display."""
        return {
            'Card Variant': self.card_variant or 'Not found',
            'Card Number (Last 4)': self.card_last4 or 'Not found',
            'Billing Cycle': self.billing_cycle or 'Not found',
            'Payment Due Date': self.payment_due_date or 'Not found',
            'Total Balance': self.total_balance or 'Not found',
            'Issuer': self.issuer or 'Unknown',
            'Transaction Count': len(self.transactions),
        }
    
    def get_transactions_df(self) -> pd.DataFrame:
        """Get transactions as a pandas DataFrame."""
        if self.transactions:
            return pd.DataFrame(self.transactions)
        return pd.DataFrame(columns=['Date', 'Description', 'Amount'])
    
    def is_complete(self) -> bool:
        """Check if all required fields were extracted."""
        return all([
            self.card_variant,
            self.card_last4,
            self.billing_cycle,
            self.payment_due_date,
            self.total_balance
        ])


class StatementParser(ABC):
    """
    Abstract base class for credit card statement parsers.
    Each issuer-specific parser should inherit from this class.
    """
    
    def __init__(self):
        self.raw_text: str = ""
        self.cleaned_text: str = ""
        self.issuer_name: str = "Unknown"
    
    def parse(self, text: str) -> StatementData:
        """
        Main parsing method that coordinates the extraction process.
        
        Args:
            text: Raw text extracted from PDF
            
        Returns:
            StatementData object with extracted information
        """
        self.raw_text = text
        self.cleaned_text = clean_text(text)
        
        data = StatementData()
        data.issuer = self.issuer_name
        data.raw_text = text
        
        # Call specific extraction methods
        data.card_variant = self.extract_card_variant()
        data.card_last4 = self.extract_card_last4()
        data.billing_cycle = self.extract_billing_cycle()
        data.payment_due_date = self.extract_payment_due_date()
        data.total_balance = self.extract_total_balance()
        data.transactions = self.extract_transactions()
        
        return data
    
    @abstractmethod
    def extract_card_variant(self) -> Optional[str]:
        """Extract the credit card variant/name."""
        pass
    
    @abstractmethod
    def extract_card_last4(self) -> Optional[str]:
        """Extract the last 4 digits of the card number."""
        pass
    
    @abstractmethod
    def extract_billing_cycle(self) -> Optional[str]:
        """Extract the billing cycle date range."""
        pass
    
    @abstractmethod
    def extract_payment_due_date(self) -> Optional[str]:
        """Extract the payment due date."""
        pass
    
    @abstractmethod
    def extract_total_balance(self) -> Optional[str]:
        """Extract the total balance or amount due."""
        pass
    
    def extract_transactions(self) -> List[Dict[str, str]]:
        """
        Extract transaction details from the statement.
        Default implementation - can be overridden by specific parsers.
        
        Returns:
            List of transaction dictionaries with Date, Description, Amount
        """
        transactions = []
        lines = self.cleaned_text.split('\n')
        
        # Look for transaction patterns: date, description, amount
        transaction_pattern = r'(\d{1,2}/\d{1,2}/\d{4})\s+(.+?)\s+\$?([\d,]+\.\d{2})'
        
        for line in lines:
            # Skip lines that look like headers or summaries
            if any(skip in line.lower() for skip in ['date', 'description', 'amount', 'payment', 'balance', 'statement']):
                continue
                
            match = re.search(transaction_pattern, line)
            if match:
                date_str = match.group(1)
                desc = match.group(2).strip()
                amount = match.group(3)
                
                # Basic validation - description should be reasonable length
                if 3 < len(desc) < 100:
                    transactions.append({
                        'Date': date_str,
                        'Description': desc,
                        'Amount': f"${amount}"
                    })
        
        return transactions
    
    def extract_transactions_from_tables(self, tables: List[List[List[str]]]) -> List[Dict[str, str]]:
        """
        Extract transactions from pdfplumber table extraction.
        
        Args:
            tables: List of tables from pdfplumber
            
        Returns:
            List of transaction dictionaries
        """
        transactions = []
        
        for table in tables:
            if not table or len(table) < 2:
                continue
            
            # Try to identify the header row
            header = None
            start_row = 0
            
            for i, row in enumerate(table[:3]):  # Check first 3 rows for header
                if row and any(cell and ('date' in str(cell).lower() or 'description' in str(cell).lower()) for cell in row):
                    header = [str(cell).lower() if cell else '' for cell in row]
                    start_row = i + 1
                    break
            
            if not header:
                # Assume first row is header
                if table[0]:
                    header = [str(cell).lower() if cell else '' for cell in table[0]]
                    start_row = 1
            
            # Find column indices
            date_idx = description_idx = amount_idx = None
            for idx, col in enumerate(header):
                if 'date' in col:
                    date_idx = idx
                elif 'description' in col or 'merchant' in col or 'transaction' in col:
                    description_idx = idx
                elif 'amount' in col or 'charge' in col:
                    amount_idx = idx
            
            # Extract transactions
            for row in table[start_row:]:
                if not row or len(row) < 2:
                    continue
                
                try:
                    date = str(row[date_idx]) if date_idx is not None and date_idx < len(row) else None
                    desc = str(row[description_idx]) if description_idx is not None and description_idx < len(row) else None
                    amount = str(row[amount_idx]) if amount_idx is not None and amount_idx < len(row) else None
                    
                    # Validate the data
                    if date and desc and amount:
                        # Check if date looks valid
                        if re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', date):
                            # Clean amount
                            amount_clean = re.sub(r'[^\d.,]', '', amount)
                            if amount_clean and '.' in amount_clean:
                                transactions.append({
                                    'Date': date.strip(),
                                    'Description': desc.strip(),
                                    'Amount': f"${amount_clean}"
                                })
                except (IndexError, ValueError):
                    continue
        
        return transactions
    
    def search_pattern(self, pattern: str, flags: int = re.IGNORECASE) -> Optional[re.Match]:
        """
        Helper method to search for a regex pattern in cleaned text.
        
        Args:
            pattern: Regex pattern to search for
            flags: Regex flags
            
        Returns:
            Match object or None
        """
        return re.search(pattern, self.cleaned_text, flags)
    
    def search_multiple_patterns(self, patterns: list, flags: int = re.IGNORECASE) -> Optional[str]:
        """
        Try multiple regex patterns and return the first match.
        
        Args:
            patterns: List of regex patterns to try
            flags: Regex flags
            
        Returns:
            Matched string or None
        """
        for pattern in patterns:
            match = self.search_pattern(pattern, flags)
            if match:
                return match.group(1) if match.groups() else match.group(0)
        return None
    
    def find_line_with_keyword(self, keyword: str) -> Optional[str]:
        """
        Find a line containing a specific keyword.
        
        Args:
            keyword: Keyword to search for
            
        Returns:
            The line containing the keyword or None
        """
        lines = self.cleaned_text.split('\n')
        for line in lines:
            if keyword.lower() in line.lower():
                return line.strip()
        return None
