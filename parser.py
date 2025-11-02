import pdfplumber
import re
import json
import argparse
import sys

# ---
# V13 PARSER FUNCTIONS - FIXED IDFC + REMOVED UNUSED PARSERS
# ---

def parse_bank_of_america(text):
    """
    Parses Bank of America credit card statements.
    """
    data = {
        'issuer': 'Bank of America',
        'cardholder_name': None,
        'account_number': None,
        'new_balance': None,
        'due_date': None,
        'min_payment': None,
    }
    
    # Name extraction - appears before address
    match = re.search(r"([A-Z][A-Z\s]+)\n\d+\s+[A-Z]", text, re.MULTILINE)
    if match:
        data['cardholder_name'] = match.group(1).strip()
    
    # Account number - format: 4147 3420 3857 3954 or with #
    match = re.search(r"Account\s*#?\s*(\d{4}\s+\d{4}\s+\d{4}\s+\d{4})", text, re.IGNORECASE)
    if match:
        data['account_number'] = match.group(1).strip()
    
    # New Balance - can be negative (credit balance)
    match = re.search(r"New\s+Balance\s+Total\s+(-?\$?[\d,]+\.?\d{0,2})", text, re.IGNORECASE)
    if match:
        balance = match.group(1).strip().replace('$', '')
        data['new_balance'] = balance
    
    # Payment Due Date
    match = re.search(r"Payment\s+Due\s+Date\s+(\d{1,2}/\d{1,2}/\d{4})", text, re.IGNORECASE)
    if match:
        data['due_date'] = match.group(1).strip()
    
    # Minimum Payment Due
    match = re.search(r"Total\s+Minimum\s+Payment\s+Due\s+\$?([\d,]+\.?\d{0,2})", text, re.IGNORECASE)
    if match:
        data['min_payment'] = match.group(1).strip()
        
    return data

def parse_icici(text):
    """
    Parses ICICI Bank credit card statements.
    """
    data = {
        'issuer': 'ICICI Bank',
        'cardholder_name': None,
        'account_number': None,
        'new_balance': None,
        'due_date': None,
        'min_payment': None,
    }
    
    # Customer Name and Card Account Number
    match = re.search(r"Customer\s+Name\s+.*?Card\s+Account\s+No\s+([A-Z][A-Z\s\.]+?)\s+(\d{4}\s+XXXX\s+XXXX\s+\d{4})", text, re.IGNORECASE | re.DOTALL)
    if match:
        data['cardholder_name'] = match.group(1).strip()
        data['account_number'] = match.group(2).strip()
    
    if not data['cardholder_name']:
        match = re.search(r"(MR\.?\s+[A-Z\s\.]+?)\s+\d{4}\s+XXXX", text, re.IGNORECASE)
        if match:
            data['cardholder_name'] = match.group(1).strip()
    
    if not data['account_number']:
        match = re.search(r"(\d{4}\s+XXXX\s+XXXX\s+\d{4})", text)
        if match:
            data['account_number'] = match.group(1).strip()

    # Your Total Amount Due - Format: "08/03/2016 | 150.00 | 2,880.06"
    match = re.search(r"Your\s+Total\s+Amount\s+Due\s+\d{2}/\d{2}/\d{4}\s+\|?\s*[\d,]+\.?\d{0,2}\s+\|?\s*([\d,]+\.?\d{0,2})", text, re.IGNORECASE)
    if match:
        data['new_balance'] = match.group(1).strip()
    
    if not data['new_balance']:
        match = re.search(r"\|\s*([\d,]+\.\d{2})\s*$", text, re.MULTILINE)
        if match:
            data['new_balance'] = match.group(1).strip()

    # Due Date with colon
    match = re.search(r"Due\s+Date\s*:\s*(\d{2}/\d{2}/\d{4})", text, re.IGNORECASE)
    if match:
        data['due_date'] = match.group(1).strip()

    # Minimum Amount Due - from format: "08/03/2016 | 150.00 | 2,880.06"
    match = re.search(r"Minimum\s+Amount\s+Due\s+Your\s+Total\s+Amount\s+Due\s+\d{2}/\d{2}/\d{4}\s+\|?\s*([\d,]+\.?\d{0,2})", text, re.IGNORECASE)
    if match:
        data['min_payment'] = match.group(1).strip()
    
    if not data['min_payment']:
        match = re.search(r"\d{2}/\d{2}/\d{4}\s+\|\s*([\d,]+\.\d{2})\s+\|", text)
        if match:
            data['min_payment'] = match.group(1).strip()
        
    return data

def parse_idfc(text):
    """
    Parses IDFC FIRST Bank credit card statements.
    """
    data = {
        'issuer': 'IDFC FIRST Bank',
        'cardholder_name': None,
        'account_number': None,
        'new_balance': None,
        'due_date': None,
        'min_payment': None,
    }
    
    # Cardholder name - appears right after "FIRST"
    match = re.search(r"FIRST\s+([A-Z][A-Za-z\s]+?)\s+Statement Date", text, re.IGNORECASE)
    if match:
        data['cardholder_name'] = match.group(1).strip()
    
    # Account Number - need to search more flexibly
    # Pattern: "Account Number" followed by digits (possibly many lines later)
    match = re.search(r"Account Number\s+(\d{10,})", text, re.IGNORECASE)
    if match:
        data['account_number'] = match.group(1).strip()
    
    # If that doesn't work, just find any 11+ digit number after "Account Number"
    if not data['account_number']:
        match = re.search(r"Account Number.*?(\d{10,})", text, re.IGNORECASE | re.DOTALL)
        if match:
            data['account_number'] = match.group(1).strip()
    
    # Total Amount Due - search for "r" followed by amount pattern
    # The format in the text is: "r 29,147.25 r 1,457.36" on its own line
    # Look for pattern: "r" space digits,digits.digits
    match = re.search(r"r\s+([\d,]+\.[\d]{2})\s+r\s+([\d,]+\.[\d]{2})", text)
    if match:
        data['new_balance'] = match.group(1).strip()
        data['min_payment'] = match.group(2).strip()
    
    # Payment Due Date - find two consecutive dates
    match = re.search(r"(\d{2}/\d{2}/\d{4})\s+(\d{2}/\d{2}/\d{4})", text)
    if match:
        # First date is statement date, second is payment due date
        data['due_date'] = match.group(2).strip()
        
    return data

def parse_cfpb(text):
    """
    Parses CFPB sample statements.
    """
    data = {
        'issuer': 'CFPB Sample',
        'cardholder_name': None,
        'account_number': None,
        'new_balance': None,
        'due_date': None,
        'min_payment': None,
    }
    
    match = re.search(r"Name:\s*([^\n]+)", text)
    if match:
        name = match.group(1).strip()
        if "For Lost" in name:
            name = name.split("For Lost")[0].strip()
        if "Address:" in name:
            name = name.split("Address:")[0].strip()
        data['cardholder_name'] = name
        
    match = re.search(r"Account Number:\s*(\S+)", text)
    if match:
        data['account_number'] = match.group(1).strip()

    match = re.search(r"New Balance:\s*\$([\d,]+\.\d{2})", text)
    if match:
        data['new_balance'] = match.group(1).strip()

    match = re.search(r"Payment Due Date[:\s]+(\S+)", text)
    if match:
        data['due_date'] = match.group(1).strip()

    match = re.search(r"Minimum Payment[:\s]+\$?([\d,]+\.?\d*)", text)
    if match:
        data['min_payment'] = match.group(1).strip()
        
    return data


# ---
# V13 ROUTER FUNCTION - CLEANED UP
# ---
def parse_statement(pdf_path, debug=False):
    """
    Opens a PDF, loops through all pages, and routes text to the correct parser.
    Supports: Bank of America, ICICI Bank, IDFC FIRST Bank, and CFPB Sample.
    """
    results = []
    idfc_parsed = False  # Flag to ensure IDFC is only parsed once
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_number, page in enumerate(pdf.pages):
                text = page.extract_text(x_tolerance=2)
                
                if not text or len(text.strip()) < 20:
                    if debug:
                        print(f"Page {page_number + 1}: No text extracted", file=sys.stderr)
                    continue
                
                text_lower = text.lower()
                text_norm = "".join(text_lower.split())
                
                if debug:
                    print(f"--- TEXT FROM PAGE {page_number + 1} ---")
                    print(text)
                    print(f"--- NORMALIZED CHECK_TEXT ---")
                    print(text_norm[:200])
                    print("---------------------------------")

                # Router logic - only active parsers
                
                # Check for IDFC FIRST Bank (only parse first page with account info)
                if (("idfc" in text_lower and "first" in text_lower) or \
                   ("always you" in text_lower and "first" in text_lower)) and \
                   "account number" in text_lower and not idfc_parsed:
                    print(f"Found IDFC FIRST Bank (Page {page_number + 1})...", file=sys.stderr)
                    results.append(parse_idfc(text))
                    idfc_parsed = True
                
                # Check for Bank of America
                elif ("bank of america" in text_lower or "bankofamerica.com" in text_lower) and \
                   ("new balance" in text_lower or "payment due date" in text_lower):
                    print(f"Found Bank of America (Page {page_number + 1})...", file=sys.stderr)
                    results.append(parse_bank_of_america(text))
                    
                # ICICI Bank
                elif ("icici bank" in text_lower or "icicibank.com" in text_lower) and \
                     "customer name" in text_lower and "card account no" in text_lower:
                    print(f"Found ICICI (Page {page_number + 1})...", file=sys.stderr)
                    results.append(parse_icici(text))
                    
                # CFPB Sample
                elif "building blocks student handout" in text_lower or \
                     ("account summary" in text_lower and "susan doe" in text_lower):
                    print(f"Found CFPB Sample (Page {page_number + 1})...", file=sys.stderr)
                    results.append(parse_cfpb(text))

    except Exception as e:
        print(f"Error opening or processing PDF {pdf_path}: {e}", file=sys.stderr)
        return [{"error": str(e)}]

    if not results:
        return [{"error": f"No supported statements found in {pdf_path}"}]
        
    return results

# --- Command line interface ---
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Parse a credit card statement PDF.")
    parser.add_argument('--file', type=str, required=True, help="Path to the PDF statement")
    parser.add_argument('--debug', action='store_true', help="Print extracted text for debugging")
    args = parser.parse_args()

    parsed_data = parse_statement(args.file, args.debug)
    print(json.dumps(parsed_data, indent=2))