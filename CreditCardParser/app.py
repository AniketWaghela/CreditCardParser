"""
Streamlit Web Application for Credit Card Statement Parser
Supports parsing statements from 5 different credit card issuers.
"""

import streamlit as st
import pdfplumber
from parsers import get_parser, detect_issuer, PARSER_MAP
import io


def extract_text_from_pdf(pdf_file) -> tuple:
    """
    Extract text content and tables from uploaded PDF file.
    
    Args:
        pdf_file: Uploaded PDF file object from Streamlit
        
    Returns:
        Tuple of (text, list of tables)
    """
    text = ""
    tables = []
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
                
                # Extract tables from each page
                page_tables = page.extract_tables()
                if page_tables:
                    tables.extend(page_tables)
    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return "", []
    
    return text, tables


def parse_statement(pdf_file, issuer_name=None):
    """
    Parse a credit card statement PDF.
    
    Args:
        pdf_file: Uploaded PDF file
        issuer_name: Name of the issuer (optional, will auto-detect if None)
        
    Returns:
        StatementData object with extracted information
    """
    # Extract text and tables from PDF
    with st.spinner("Extracting text from PDF..."):
        text, tables = extract_text_from_pdf(pdf_file)
    
    if not text:
        st.error("Could not extract text from PDF. Please ensure the PDF is not encrypted or scanned.")
        return None
    
    # Auto-detect issuer if not provided
    if issuer_name is None:
        with st.spinner("Detecting credit card issuer..."):
            issuer_name = detect_issuer(text)
        
        if issuer_name:
            st.success(f"Detected issuer: {issuer_name}")
        else:
            st.warning("Could not auto-detect issuer. Please select manually.")
            return None
    
    # Get appropriate parser
    try:
        parser = get_parser(issuer_name)
    except ValueError as e:
        st.error(str(e))
        return None
    
    # Parse the statement with tables
    with st.spinner("Parsing statement..."):
        data = parser.parse(text)
        # Try to extract transactions from tables if available
        if tables and not data.transactions:
            data.transactions = parser.extract_transactions_from_tables(tables)
    
    return data


def main():
    """Main Streamlit application."""
    
    # Page configuration
    st.set_page_config(
        page_title="Credit Card Statement Parser",
        page_icon="💳",
        layout="wide"
    )
    
    # Title and description
    st.title("💳 Credit Card Statement Parser")
    st.markdown("""
    Upload your credit card statement PDF to automatically extract key information.
    
    **Supported Issuers:**
    - American Express
    - Chase
    - Citibank
    - Bank of America
    - Discover
    
    **Extracted Information:**
    - Card Variant/Type
    - Last 4 Digits of Card Number
    - Billing Cycle Period
    - Payment Due Date
    - Total Balance/Amount Due
    """)
    
    st.divider()
    
    # Sidebar for file upload and options
    with st.sidebar:
        st.header("Upload Statement")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a PDF file",
            type="pdf",
            help="Upload your credit card statement in PDF format"
        )
        
        st.divider()
        
        # Issuer selection (optional)
        st.header("Options")
        auto_detect = st.checkbox("Auto-detect issuer", value=True)
        
        selected_issuer = None
        if not auto_detect:
            selected_issuer = st.selectbox(
                "Select your credit card issuer",
                options=list(PARSER_MAP.keys())
            )
        
        st.divider()
        
        # Information
        st.header("ℹ️ Information")
        st.markdown("""
        This tool extracts text from digitally-generated PDF statements.
        
        **Note:** 
        - Scanned or image-based PDFs are not supported
        - Password-protected PDFs must be unlocked first
        - Accuracy depends on statement format consistency
        """)
    
    # Main content area
    if uploaded_file is not None:
        # Display file info
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        
        # Parse button
        if st.button("Parse Statement", type="primary"):
            issuer = None if auto_detect else selected_issuer
            
            # Parse the statement
            result = parse_statement(uploaded_file, issuer)
            
            if result:
                st.divider()
                st.header("📊 Extraction Results")
                
                # Display results in a nice format
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("Statement Details")
                    
                    # Create a results dictionary
                    results_dict = result.to_dict()
                    
                    # Display each field (except transaction count for now)
                    for field, value in results_dict.items():
                        if field not in ['Issuer', 'Transaction Count']:
                            st.metric(label=field, value=value)
                
                with col2:
                    st.subheader("Summary")
                    
                    # Completeness indicator
                    if result.is_complete():
                        st.success("✅ All fields extracted successfully!")
                    else:
                        st.warning("⚠️ Some fields could not be extracted")
                    
                    # Issuer info
                    st.info(f"**Issuer:** {result.issuer}")
                    
                    # Transaction count
                    st.metric("Transactions Found", len(result.transactions))
                    
                    # Display raw data as expandable JSON
                    with st.expander("View Raw Data"):
                        st.json(results_dict)
                
                # Transactions section
                if result.transactions:
                    st.divider()
                    st.header("💳 Transaction Details")
                    
                    # Get transactions as DataFrame
                    transactions_df = result.get_transactions_df()
                    
                    # Display transaction count and total
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Transactions", len(transactions_df))
                    with col2:
                        # Calculate total spent
                        total_spent = sum(float(t['Amount'].replace('$', '').replace(',', '')) 
                                        for t in result.transactions)
                        st.metric("Total Spent", f"${total_spent:,.2f}")
                    with col3:
                        # Average transaction
                        avg_transaction = total_spent / len(transactions_df) if len(transactions_df) > 0 else 0
                        st.metric("Average Transaction", f"${avg_transaction:,.2f}")
                    
                    # Display transactions table
                    st.dataframe(
                        transactions_df,
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    # Transaction download
                    csv_transactions = transactions_df.to_csv(index=False)
                    st.download_button(
                        label="Download Transactions CSV",
                        data=csv_transactions,
                        file_name=f"transactions_{uploaded_file.name.replace('.pdf', '')}.csv",
                        mime="text/csv"
                    )
                else:
                    st.info("ℹ️ No transactions found in the statement")
                
                # Raw text viewer
                with st.expander("📄 View Complete PDF Text"):
                    st.text_area(
                        "Raw Extracted Text",
                        value=result.raw_text,
                        height=400,
                        disabled=True
                    )
                
                # Download option
                st.divider()
                st.subheader("💾 Export Data")
                
                # Create CSV export
                import pandas as pd
                df = pd.DataFrame([results_dict])
                csv = df.to_csv(index=False)
                
                st.download_button(
                    label="Download as CSV",
                    data=csv,
                    file_name=f"statement_data_{uploaded_file.name.replace('.pdf', '')}.csv",
                    mime="text/csv"
                )
    
    else:
        # Display placeholder when no file is uploaded
        st.info("👈 Please upload a PDF file to get started")
        
        # Example/Demo section
        with st.expander("📖 How to Use"):
            st.markdown("""
            ### Steps:
            1. **Upload your statement**: Click on "Browse files" in the sidebar
            2. **Choose detection method**: 
               - Auto-detect (recommended): Let the app identify your card issuer
               - Manual selection: Choose your issuer from the dropdown
            3. **Parse**: Click the "Parse Statement" button
            4. **Review**: Check the extracted information
            5. **Export**: Download the results as CSV if needed
            
            ### Tips:
            - Ensure your PDF is a digitally-generated statement (not a scan)
            - If auto-detection fails, try manual selection
            - Some statement formats may vary; accuracy depends on format consistency
            """)


if __name__ == "__main__":
    main()
