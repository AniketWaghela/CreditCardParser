"""
Demo script to showcase the enhanced transaction extraction feature.
"""

import pdfplumber
from parsers import get_parser, detect_issuer


def demo_parser():
    """Demonstrate the parser with a sample PDF."""
    
    print("\n" + "="*80)
    print("💳 CREDIT CARD STATEMENT PARSER - TRANSACTION EXTRACTION DEMO")
    print("="*80)
    
    # Use Chase sample
    pdf_path = "test_statements/sample_chase.pdf"
    
    print(f"\n📄 Parsing: {pdf_path}")
    print("-"*80)
    
    # Extract text and tables
    with pdfplumber.open(pdf_path) as pdf:
        text = ""
        tables = []
        for page in pdf.pages:
            text += page.extract_text() + "\n"
            tables.extend(page.extract_tables())
    
    # Auto-detect and parse
    issuer = detect_issuer(text)
    parser = get_parser(issuer)
    data = parser.parse(text)
    
    # Extract transactions from tables
    if tables:
        data.transactions = parser.extract_transactions_from_tables(tables)
    
    # Display summary
    print(f"\n📊 STATEMENT SUMMARY")
    print("-"*80)
    print(f"Issuer:           {data.issuer}")
    print(f"Card:             {data.card_variant}")
    print(f"Last 4 Digits:    {data.card_last4}")
    print(f"Billing Period:   {data.billing_cycle}")
    print(f"Due Date:         {data.payment_due_date}")
    print(f"Total Balance:    {data.total_balance}")
    print(f"Transactions:     {len(data.transactions)}")
    
    # Display transactions
    if data.transactions:
        print(f"\n💳 TRANSACTION DETAILS")
        print("-"*80)
        print(f"{'#':<4} {'Date':<12} {'Description':<35} {'Amount':>12}")
        print("-"*80)
        
        total = 0.0
        for i, txn in enumerate(data.transactions, 1):
            amount_val = float(txn['Amount'].replace('$', '').replace(',', ''))
            total += amount_val
            print(f"{i:<4} {txn['Date']:<12} {txn['Description']:<35} {txn['Amount']:>12}")
        
        print("-"*80)
        print(f"{'TOTAL:':<51} ${total:>11,.2f}")
        print("-"*80)
    
    # Show what can be done with the data
    print(f"\n✨ WHAT YOU CAN DO WITH THIS DATA:")
    print("-"*80)
    print("✅ Export to CSV for Excel/Sheets")
    print("✅ Categorize spending by merchant")
    print("✅ Track monthly expenses")
    print("✅ Generate spending reports")
    print("✅ Analyze transaction patterns")
    print("✅ Budget tracking and forecasting")
    
    # Show transaction DataFrame
    print(f"\n📊 DATA STRUCTURE (pandas DataFrame):")
    print("-"*80)
    df = data.get_transactions_df()
    print(df.to_string(index=False))
    
    print(f"\n{'='*80}")
    print("🎉 Demo complete! All transaction data successfully extracted.")
    print("="*80)
    print("\n💡 Try it yourself:")
    print("   ./dev.sh run        # Start the web app")
    print("   Upload any PDF      # See full transaction details\n")


if __name__ == "__main__":
    demo_parser()
