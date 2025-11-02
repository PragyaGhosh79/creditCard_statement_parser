# Credit Card PDF Parser

A Python-based credit card statement parser that extracts key information from PDF statements of multiple banks.

## Features

Extracts 5 key details from credit card statements:
- 🏦 **Issuer/Bank Name**
- 👤 **Cardholder Name**
- 💳 **Account Number**
- 💰 **New Balance/Total Amount Due**
- 📅 **Payment Due Date**
- 💵 **Minimum Payment Due**

## Supported Banks

- ✅ Bank of America(Citi Bank)
- ✅ ICICI Bank
- ✅ IDFC FIRST Bank
- ✅ CFPB Sample Statements

## Requirements

```bash
pip install pdfplumber
```

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/credit_card_parser.git
cd credit_card_parser
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python parser.py --file path/to/statement.pdf
```

### With Debug Mode

```bash
python parser.py --file path/to/statement.pdf --debug
```

Debug mode shows the extracted text from each page, helpful for troubleshooting.

## Example Output

```json
[
  {
    "issuer": "IDFC FIRST Bank",
    "cardholder_name": "Sanjay Shrivastava",
    "account_number": "30100000786840",
    "new_balance": "29,147.25",
    "due_date": "11/09/2021",
    "min_payment": "1,457.36"
  }
]
```

## Project Structure

```
credit_card_parser/
├── parser.py                 # Main parser script
├── sample_statements/        # Sample PDF statements
│   ├── icici_creditcard_statement.pdf
│   ├── idfc_creditcard_statement.pdf
│   ├── citi_creditcard_statement.pdf
│   └── cfpb_creditcard_statement.pdf
├── requirements.txt          # Python dependencies
└── README.md                # Project documentation
```

## How It Works

1. **PDF Text Extraction**: Uses `pdfplumber` to extract text from PDF pages
2. **Bank Detection**: Identifies the bank using unique keywords and patterns
3. **Regex Parsing**: Custom regex patterns extract specific fields for each bank
4. **JSON Output**: Returns parsed data in structured JSON format

## Adding New Banks

To add support for a new bank:

1. Create a new parser function (e.g., `parse_new_bank()`)
2. Add bank detection logic in the router function
3. Define regex patterns to extract the 5 key fields

## Error Handling

- Returns error message if no supported statements found
- Skips pages with no extractable text
- Handles malformed PDFs gracefully

## Limitations

- Only works with text-based PDFs (not scanned images)
- Bank-specific layout changes may require regex updates
- Multi-page statements may produce multiple results

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License

## Author

Created by Pragya Ghosh

## Acknowledgments

- Uses [pdfplumber](https://github.com/jsvine/pdfplumber) for PDF text extraction
- Sample statements used for testing purposes only