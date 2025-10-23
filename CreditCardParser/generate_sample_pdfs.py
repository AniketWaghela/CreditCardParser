"""
Generate sample credit card statement PDFs for testing the parser.
This script creates realistic-looking statements for all 5 supported issuers.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from datetime import datetime, timedelta
import os


def create_amex_statement(filename="sample_amex.pdf"):
    """Generate a sample American Express statement."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#006FCF'),
        spaceAfter=20,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#006FCF'),
        spaceAfter=10,
    )
    
    # Header
    story.append(Paragraph("American Express", title_style))
    story.append(Paragraph("The Platinum Card® Statement", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    # Account Summary
    story.append(Paragraph("Account Summary", heading_style))
    
    account_data = [
        ['Account Number:', 'XXXXX-XXXXX-54321'],
        ['Statement Period:', '09/22/2025 - 10/22/2025'],
        ['Payment Due Date:', '11/15/2025'],
        ['New Balance:', '$3,458.92'],
        ['Minimum Payment Due:', '$150.00'],
    ]
    
    account_table = Table(account_data, colWidths=[2.5*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 0.4*inch))
    
    # Transaction Details
    story.append(Paragraph("Transaction Details", heading_style))
    
    transaction_data = [
        ['Date', 'Description', 'Amount'],
        ['09/23/2025', 'Delta Airlines', '$589.00'],
        ['09/25/2025', 'Hilton Hotels', '$325.50'],
        ['09/28/2025', 'Amazon.com', '$156.78'],
        ['10/01/2025', 'Whole Foods Market', '$87.42'],
        ['10/05/2025', 'Apple Store', '$1,299.99'],
        ['10/10/2025', 'Starbucks', '$15.23'],
        ['10/15/2025', 'Uber', '$42.50'],
        ['10/18/2025', 'Restaurant Dining', '$127.85'],
        ['10/20/2025', 'Gas Station', '$65.00'],
    ]
    
    transaction_table = Table(transaction_data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    transaction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#006FCF')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    
    story.append(transaction_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Footer
    story.append(Paragraph(
        "Thank you for being a Cardmember. Visit americanexpress.com for account details.",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✅ Created: {filename}")


def create_chase_statement(filename="sample_chase.pdf"):
    """Generate a sample Chase statement."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#117ACA'),
        spaceAfter=20,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#117ACA'),
        spaceAfter=10,
    )
    
    # Header
    story.append(Paragraph("Chase", title_style))
    story.append(Paragraph("Chase Sapphire Preferred® Credit Card", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    # Account Information
    story.append(Paragraph("Account Information", heading_style))
    
    account_data = [
        ['Account ending in:', '****-****-****-9876'],
        ['Statement Period:', '09/22/2025 - 10/22/2025'],
        ['Payment Due Date:', '11/18/2025'],
        ['New Balance:', '$2,847.63'],
        ['Minimum Payment Due:', '$95.00'],
        ['Available Credit:', '$17,152.37'],
    ]
    
    account_table = Table(account_data, colWidths=[2.5*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 0.4*inch))
    
    # Transactions
    story.append(Paragraph("Transactions", heading_style))
    
    transaction_data = [
        ['Date', 'Description', 'Amount'],
        ['09/23/2025', 'Southwest Airlines', '$412.80'],
        ['09/26/2025', 'Marriott Hotel', '$289.50'],
        ['09/30/2025', 'Target', '$124.35'],
        ['10/03/2025', 'Chevron Gas', '$55.00'],
        ['10/07/2025', 'Best Buy', '$899.99'],
        ['10/12/2025', 'Grocery Store', '$168.42'],
        ['10/16/2025', 'Netflix', '$15.99'],
        ['10/19/2025', 'Restaurant', '$95.28'],
        ['10/21/2025', 'Pharmacy', '$42.30'],
    ]
    
    transaction_table = Table(transaction_data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    transaction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#117ACA')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    
    story.append(transaction_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph(
        "Questions? Call 1-800-432-3117 or visit chase.com",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✅ Created: {filename}")


def create_citi_statement(filename="sample_citi.pdf"):
    """Generate a sample Citibank statement."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#003B71'),
        spaceAfter=20,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#003B71'),
        spaceAfter=10,
    )
    
    # Header
    story.append(Paragraph("Citibank", title_style))
    story.append(Paragraph("Citi Double Cash Card", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    # Account Summary
    story.append(Paragraph("Account Summary", heading_style))
    
    account_data = [
        ['Account Number:', 'XXXX-XXXX-XXXX-4567'],
        ['Billing Period:', '09/22/2025 - 10/22/2025'],
        ['Payment Due Date:', '11/20/2025'],
        ['New Balance:', '$1,923.45'],
        ['Minimum Payment Due:', '$75.00'],
        ['Credit Limit:', '$15,000.00'],
    ]
    
    account_table = Table(account_data, colWidths=[2.5*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 0.4*inch))
    
    # Transactions
    story.append(Paragraph("Transaction History", heading_style))
    
    transaction_data = [
        ['Date', 'Description', 'Amount'],
        ['09/24/2025', 'Costco Wholesale', '$234.56'],
        ['09/27/2025', 'Shell Gas Station', '$48.90'],
        ['10/01/2025', 'Home Depot', '$456.78'],
        ['10/04/2025', 'Walmart', '$87.23'],
        ['10/08/2025', 'Airlines Ticket', '$387.00'],
        ['10/11/2025', 'Hotel Booking', '$299.99'],
        ['10/14/2025', 'Restaurant', '$76.54'],
        ['10/17/2025', 'Supermarket', '$112.45'],
        ['10/20/2025', 'Online Shopping', '$89.00'],
    ]
    
    transaction_table = Table(transaction_data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    transaction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003B71')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    
    story.append(transaction_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph(
        "For questions about your account, visit citicards.com or call 1-800-950-5114",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✅ Created: {filename}")


def create_boa_statement(filename="sample_boa.pdf"):
    """Generate a sample Bank of America statement."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#E31837'),
        spaceAfter=20,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#012169'),
        spaceAfter=10,
    )
    
    # Header
    story.append(Paragraph("Bank of America", title_style))
    story.append(Paragraph("Premium Rewards Credit Card", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    # Account Details
    story.append(Paragraph("Account Details", heading_style))
    
    account_data = [
        ['Account number ending in:', '3210'],
        ['Statement Period:', '09/22/2025 through 10/22/2025'],
        ['Payment Due Date:', '11/17/2025'],
        ['New Balance:', '$4,567.89'],
        ['Minimum Payment Due:', '$125.00'],
        ['Available Credit:', '$15,432.11'],
    ]
    
    account_table = Table(account_data, colWidths=[2.5*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 0.4*inch))
    
    # Transactions
    story.append(Paragraph("Purchases and Adjustments", heading_style))
    
    transaction_data = [
        ['Date', 'Description', 'Amount'],
        ['09/23/2025', 'United Airlines', '$645.00'],
        ['09/25/2025', 'Hyatt Hotels', '$389.00'],
        ['09/29/2025', 'Tesla Supercharger', '$42.50'],
        ['10/02/2025', 'Trader Joes', '$156.78'],
        ['10/06/2025', 'Apple Store', '$1,599.00'],
        ['10/09/2025', 'Gas Station', '$68.90'],
        ['10/13/2025', 'Restaurant', '$145.00'],
        ['10/16/2025', 'CVS Pharmacy', '$54.32'],
        ['10/19/2025', 'Spotify Premium', '$16.99'],
        ['10/21/2025', 'Amazon Prime', '$139.00'],
    ]
    
    transaction_table = Table(transaction_data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    transaction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#012169')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    
    story.append(transaction_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph(
        "Contact us at bankofamerica.com or 1-800-732-9194",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✅ Created: {filename}")


def create_discover_statement(filename="sample_discover.pdf"):
    """Generate a sample Discover statement."""
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#FF6000'),
        spaceAfter=20,
    )
    
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#000000'),
        spaceAfter=10,
    )
    
    # Header
    story.append(Paragraph("Discover", title_style))
    story.append(Paragraph("Discover it® Cash Back", styles['Heading2']))
    story.append(Spacer(1, 0.3*inch))
    
    # Account Summary
    story.append(Paragraph("Account Summary", heading_style))
    
    account_data = [
        ['Account Number:', 'XXXX-XXXX-XXXX-7890'],
        ['Statement Closing Date:', '10/22/2025'],
        ['Days in Billing Period:', '09/22/2025 - 10/22/2025'],
        ['Payment Due Date:', '11/16/2025'],
        ['New Balance:', '$2,134.56'],
        ['Minimum Payment Due:', '$85.00'],
    ]
    
    account_table = Table(account_data, colWidths=[2.5*inch, 3*inch])
    account_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    
    story.append(account_table)
    story.append(Spacer(1, 0.4*inch))
    
    # Transactions
    story.append(Paragraph("Transactions This Period", heading_style))
    
    transaction_data = [
        ['Date', 'Description', 'Amount'],
        ['09/23/2025', 'JetBlue Airways', '$298.50'],
        ['09/26/2025', 'Hotels.com', '$245.00'],
        ['09/30/2025', 'Walgreens', '$34.67'],
        ['10/03/2025', 'BP Gas Station', '$52.00'],
        ['10/07/2025', 'Samsung Store', '$789.99'],
        ['10/10/2025', 'Safeway', '$134.56'],
        ['10/14/2025', 'Uber Eats', '$45.78'],
        ['10/17/2025', 'Movie Theater', '$38.50'],
        ['10/20/2025', 'Pet Store', '$67.89'],
    ]
    
    transaction_table = Table(transaction_data, colWidths=[1.5*inch, 3*inch, 1.5*inch])
    transaction_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF6000')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
    ]))
    
    story.append(transaction_table)
    story.append(Spacer(1, 0.3*inch))
    
    story.append(Paragraph(
        "Visit discover.com or call 1-800-DISCOVER for account information",
        styles['Normal']
    ))
    
    doc.build(story)
    print(f"✅ Created: {filename}")


def main():
    """Generate all sample statements."""
    print("\n🎯 Generating sample credit card statements...\n")
    
    # Create test_statements directory if it doesn't exist
    output_dir = "test_statements"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"📁 Created directory: {output_dir}\n")
    
    # Generate statements
    create_amex_statement(os.path.join(output_dir, "sample_amex.pdf"))
    create_chase_statement(os.path.join(output_dir, "sample_chase.pdf"))
    create_citi_statement(os.path.join(output_dir, "sample_citi.pdf"))
    create_boa_statement(os.path.join(output_dir, "sample_boa.pdf"))
    create_discover_statement(os.path.join(output_dir, "sample_discover.pdf"))
    
    print(f"\n✅ All sample statements created in '{output_dir}/' directory!")
    print("\n📝 You can now test the parser with these PDFs:")
    print(f"   - {output_dir}/sample_amex.pdf")
    print(f"   - {output_dir}/sample_chase.pdf")
    print(f"   - {output_dir}/sample_citi.pdf")
    print(f"   - {output_dir}/sample_boa.pdf")
    print(f"   - {output_dir}/sample_discover.pdf")
    print("\n🚀 Run the app with: uv run streamlit run app.py")


if __name__ == "__main__":
    main()
