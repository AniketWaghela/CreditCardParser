"""
Utility functions for PDF parsing and data extraction.
"""

import re
from typing import Optional, Tuple
from datetime import datetime
from dateutil import parser as date_parser


def normalize_text(text: str) -> str:
    """
    Normalize text by removing extra whitespace and standardizing format.
    
    Args:
        text: Raw text from PDF
        
    Returns:
        Normalized text
    """
    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text


def find_after(label: str, text: str, max_chars: int = 100) -> Optional[str]:
    """
    Find text that appears after a specific label.
    
    Args:
        label: The label to search for
        text: The text to search in
        max_chars: Maximum characters to return after the label
        
    Returns:
        Text following the label, or None if not found
    """
    pattern = re.escape(label) + r'\s*[:–-]?\s*(.{1,' + str(max_chars) + r'})'
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return None


def extract_date(text: str, patterns: list = None) -> Optional[str]:
    """
    Extract a date from text using various date patterns.
    
    Args:
        text: Text containing a date
        patterns: Optional list of regex patterns to try
        
    Returns:
        Extracted date string or None
    """
    if patterns is None:
        patterns = [
            r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',  # MM/DD/YYYY or MM-DD-YYYY
            r'\b(\d{4}[/-]\d{1,2}[/-]\d{1,2})\b',     # YYYY-MM-DD
            r'\b([A-Z][a-z]{2}\s+\d{1,2},?\s+\d{4})\b',  # Jan 15, 2025
            r'\b(\d{1,2}\s+[A-Z][a-z]{2}\s+\d{4})\b',    # 15 Jan 2025
        ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    
    return None


def parse_date(date_str: str) -> Optional[datetime]:
    """
    Parse a date string into a datetime object.
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        datetime object or None if parsing fails
    """
    try:
        return date_parser.parse(date_str)
    except (ValueError, TypeError):
        return None


def extract_amount(text: str) -> Optional[str]:
    """
    Extract a currency amount from text.
    
    Args:
        text: Text containing an amount
        
    Returns:
        Extracted amount string or None
    """
    # Pattern for currency amounts: $1,234.56 or 1234.56
    pattern = r'\$?\s*([\d,]+\.\d{2})'
    match = re.search(pattern, text)
    if match:
        return match.group(1).replace(',', '')
    return None


def extract_card_last4(text: str) -> Optional[str]:
    """
    Extract the last 4 digits of a credit card number.
    
    Args:
        text: Text containing card number information
        
    Returns:
        Last 4 digits or None
    """
    # Common patterns for masked card numbers
    patterns = [
        r'[*X]{4}[-\s]?[*X]{4}[-\s]?[*X]{4}[-\s]?(\d{4})',  # XXXX-XXXX-XXXX-1234
        r'[*X]{12}(\d{4})',  # XXXXXXXXXXXX1234
        r'ending\s+(?:in\s+)?(\d{4})',  # ending in 1234
        r'[*X]{4}(\d{4})',  # XXXX1234
        r'\d{4}[-\s]\d{4}[-\s]\d{4}[-\s](\d{4})',  # Full number visible
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def extract_date_range(text: str) -> Optional[Tuple[str, str]]:
    """
    Extract a date range (billing cycle) from text.
    
    Args:
        text: Text containing a date range
        
    Returns:
        Tuple of (start_date, end_date) or None
    """
    # Pattern for date ranges: 01/01/2025 - 01/31/2025
    pattern = r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s*(?:to|-|–)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
    match = re.search(pattern, text)
    if match:
        return (match.group(1), match.group(2))
    
    # Pattern for date ranges with month names
    pattern = r'([A-Z][a-z]{2}\s+\d{1,2},?\s+\d{4})\s*(?:to|-|–)\s*([A-Z][a-z]{2}\s+\d{1,2},?\s+\d{4})'
    match = re.search(pattern, text)
    if match:
        return (match.group(1), match.group(2))
    
    return None


def clean_text(text: str) -> str:
    """
    Clean extracted text by removing common artifacts and normalizing.
    
    Args:
        text: Raw text from PDF
        
    Returns:
        Cleaned text
    """
    # Remove non-ASCII characters
    text = text.encode('ascii', 'ignore').decode('ascii')
    
    # Normalize whitespace
    text = normalize_text(text)
    
    return text
