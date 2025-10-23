"""
Credit Card Statement Parser Package
Supports multiple credit card issuers with modular parser design.
"""

from .base_parser import StatementParser
from .amex_parser import AmexParser
from .chase_parser import ChaseParser
from .citi_parser import CitiParser
from .boa_parser import BOAParser
from .discover_parser import DiscoverParser

__all__ = [
    'StatementParser',
    'AmexParser',
    'ChaseParser',
    'CitiParser',
    'BOAParser',
    'DiscoverParser',
]

# Mapping of issuer names to parser classes
PARSER_MAP = {
    'American Express': AmexParser,
    'Chase': ChaseParser,
    'Citibank': CitiParser,
    'Bank of America': BOAParser,
    'Discover': DiscoverParser,
}

def get_parser(issuer_name: str) -> StatementParser:
    """
    Factory function to get the appropriate parser for a given issuer.
    
    Args:
        issuer_name: Name of the credit card issuer
        
    Returns:
        Instance of the appropriate parser class
        
    Raises:
        ValueError: If the issuer is not supported
    """
    parser_class = PARSER_MAP.get(issuer_name)
    if parser_class is None:
        raise ValueError(f"Unsupported issuer: {issuer_name}")
    return parser_class()

def detect_issuer(text: str) -> str:
    """
    Auto-detect the credit card issuer from statement text.
    
    Args:
        text: Extracted text from the PDF statement
        
    Returns:
        Detected issuer name or None if not detected
    """
    text_lower = text.lower()
    
    # Detection patterns for each issuer (order matters - check specific ones first)
    detection_patterns = {
        'American Express': ['american express', 'amex', 'americanexpress.com', 'cardmember'],
        'Bank of America': ['bank of america', 'bankofamerica.com'],
        'Citibank': ['citibank', 'citi double cash', 'citi premium', 'citicards.com'],
        'Discover': ['discover it', 'discover card', 'discover.com'],
        'Chase': ['chase sapphire', 'chase freedom', 'jpmorgan chase', 'chase.com'],
    }
    
    for issuer, patterns in detection_patterns.items():
        if any(pattern in text_lower for pattern in patterns):
            return issuer
    
    return None
