# Credit Card Statement Parser

Parser for extracting info from credit card statement PDFs.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

CLI:
```bash
python main.py <path_to_pdf>
```

Web App:
# Backend (port 5001)
```bash
cd backend
npm install
npm start
```
# Frontend (port 3000)
```bash
cd frontend
npm install
npm start
```

## Supported Banks

- HDFC Bank
- ICICI Bank
- SBI
- Axis Bank
- Kotak Mahindra Bank

## Data Extracted

1. Card last 4 digits
2. Billing cycle
3. Total amount due
4. Payment due date
5. Issuer name