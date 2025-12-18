# Credit Card Statement Parser Assignment(SURE FINANCE) 

Parser for extracting info from credit card statement PDFs. Supports 5 major Indian banks.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py <path_to_pdf>
```

# Supported Banks

- HDFC Bank
- ICICI Bank
- SBI (State Bank of India)
- Axis Bank
- Kotak Mahindra Bank

## Data Extracted

Each parser extracts:
1. Card last 4 digits
2. Billing cycle
3. Total amount due
4. Payment due date
5. Issuer name