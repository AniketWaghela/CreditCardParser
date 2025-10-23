# Sample Credit Card Statements

This directory contains automatically generated sample credit card statement PDFs for testing the parser.

## Generated Files

- **sample_amex.pdf** - American Express Platinum Card statement
- **sample_chase.pdf** - Chase Sapphire Preferred statement
- **sample_citi.pdf** - Citi Double Cash Card statement
- **sample_boa.pdf** - Bank of America Premium Rewards statement
- **sample_discover.pdf** - Discover it Cash Back statement

## Sample Data in Each Statement

All statements contain the following extractable information:

### American Express (sample_amex.pdf)

- **Card Variant:** The Platinum Card®
- **Last 4 Digits:** 54321
- **Billing Cycle:** 09/22/2025 - 10/22/2025
- **Payment Due Date:** 11/15/2025
- **Total Balance:** $3,458.92

### Chase (sample_chase.pdf)

- **Card Variant:** Chase Sapphire Preferred® Credit Card
- **Last 4 Digits:** 9876
- **Billing Cycle:** 09/22/2025 - 10/22/2025
- **Payment Due Date:** 11/18/2025
- **Total Balance:** $2,847.63

### Citibank (sample_citi.pdf)

- **Card Variant:** Citi Double Cash Card
- **Last 4 Digits:** 4567
- **Billing Cycle:** 09/22/2025 - 10/22/2025
- **Payment Due Date:** 11/20/2025
- **Total Balance:** $1,923.45

### Bank of America (sample_boa.pdf)

- **Card Variant:** Premium Rewards Credit Card
- **Last 4 Digits:** 3210
- **Billing Cycle:** 09/22/2025 - 10/22/2025
- **Payment Due Date:** 11/17/2025
- **Total Balance:** $4,567.89

### Discover (sample_discover.pdf)

- **Card Variant:** Discover it® Cash Back
- **Last 4 Digits:** 7890
- **Billing Cycle:** 09/22/2025 - 10/22/2025
- **Payment Due Date:** 11/16/2025
- **Total Balance:** $2,134.56

## How to Use

1. **Upload to Streamlit App:**

   - Run: `uv run streamlit run app.py`
   - Upload any of these PDFs through the web interface
   - View the extracted data

2. **Test with CLI Script:**
   - Run: `uv run python test_parser.py`
   - This will test all sample PDFs and display results

## Regenerate Samples

To regenerate the sample PDFs:

```bash
uv run python generate_sample_pdfs.py
```

This will overwrite existing sample files with fresh copies.

## Note

These are synthetic statements created for testing purposes only. They contain realistic-looking data but are not actual financial documents.
