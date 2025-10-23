"""
Test script to verify the parser works with all sample PDFs.
This provides a CLI interface to test parsing without running Streamlit.
"""

import pdfplumber
from parsers import get_parser, detect_issuer
import os
from pathlib import Path


def test_single_pdf(pdf_path, issuer_name=None):
    """Test parsing a single PDF file."""
    print(f"\n{'='*70}")
    print(f"📄 Testing: {pdf_path}")
    print(f"{'='*70}")
    
    # Extract text and tables
    text = ""
    tables = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                
                # Extract tables
                page_tables = page.extract_tables()
                if page_tables:
                    tables.extend(page_tables)
    except Exception as e:
        print(f"❌ Error reading PDF: {e}")
        return False
    
    if not text:
        print("❌ No text extracted from PDF")
        return False
    
    print(f"✅ Extracted {len(text)} characters of text")
    print(f"✅ Found {len(tables)} table(s)")
    
    # Auto-detect issuer if not provided
    if issuer_name is None:
        issuer_name = detect_issuer(text)
        if issuer_name:
            print(f"✅ Auto-detected issuer: {issuer_name}")
        else:
            print("❌ Could not auto-detect issuer")
            return False
    else:
        print(f"📌 Using specified issuer: {issuer_name}")
    
    # Get parser and parse
    try:
        parser = get_parser(issuer_name)
        data = parser.parse(text)
        # Try to extract from tables if available
        if tables and not data.transactions:
            data.transactions = parser.extract_transactions_from_tables(tables)
    except Exception as e:
        print(f"❌ Error parsing: {e}")
        return False
    
    # Display results
    print(f"\n📊 EXTRACTION RESULTS:")
    print(f"{'-'*70}")
    
    results = data.to_dict()
    for field, value in results.items():
        status = "✅" if value != "Not found" and value != 0 else "❌"
        print(f"{status} {field:.<40} {value}")
    
    print(f"{'-'*70}")
    
    # Display transactions if any
    if data.transactions:
        print(f"\n💳 TRANSACTIONS ({len(data.transactions)} found):")
        print(f"{'-'*70}")
        for i, txn in enumerate(data.transactions, 1):
            print(f"{i}. {txn['Date']:12} | {txn['Description']:30} | {txn['Amount']:>12}")
        print(f"{'-'*70}")
        
        # Calculate total
        total = sum(float(t['Amount'].replace('$', '').replace(',', '')) for t in data.transactions)
        print(f"{'Total:':45} ${total:,.2f}")
        print(f"{'-'*70}")
    else:
        print("\nℹ️  No transactions extracted")
    
    # Check completeness
    if data.is_complete():
        print("✅ All fields extracted successfully!")
        return True
    else:
        print("⚠️  Some fields were not extracted")
        return False


def test_all_samples():
    """Test all sample PDFs in the test_statements directory."""
    print("\n" + "="*70)
    print("🧪 TESTING CREDIT CARD STATEMENT PARSER")
    print("="*70)
    
    test_dir = Path("test_statements")
    
    if not test_dir.exists():
        print(f"❌ Test directory '{test_dir}' not found")
        print("💡 Run 'python generate_sample_pdfs.py' to create sample PDFs")
        return
    
    # Find all PDF files
    pdf_files = sorted(test_dir.glob("*.pdf"))
    
    if not pdf_files:
        print(f"❌ No PDF files found in '{test_dir}'")
        print("💡 Run 'python generate_sample_pdfs.py' to create sample PDFs")
        return
    
    print(f"\n📁 Found {len(pdf_files)} PDF file(s) to test\n")
    
    # Test each PDF
    results = {}
    for pdf_file in pdf_files:
        success = test_single_pdf(str(pdf_file))
        results[pdf_file.name] = success
    
    # Summary
    print("\n" + "="*70)
    print("📈 TEST SUMMARY")
    print("="*70)
    
    total = len(results)
    passed = sum(1 for success in results.values() if success)
    failed = total - passed
    
    for filename, success in results.items():
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} - {filename}")
    
    print(f"\n{'='*70}")
    print(f"Total: {total} | Passed: {passed} | Failed: {failed}")
    
    if failed == 0:
        print("🎉 All tests passed!")
    else:
        print(f"⚠️  {failed} test(s) failed")
    
    print(f"{'='*70}\n")
    
    return passed == total


def main():
    """Main function with CLI interface."""
    import sys
    
    if len(sys.argv) > 1:
        # Test specific file
        pdf_path = sys.argv[1]
        if not os.path.exists(pdf_path):
            print(f"❌ File not found: {pdf_path}")
            return
        
        issuer = sys.argv[2] if len(sys.argv) > 2 else None
        test_single_pdf(pdf_path, issuer)
    else:
        # Test all samples
        test_all_samples()


if __name__ == "__main__":
    main()
