import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict

from extractors import extract_text
from parsers import ParserFactory

def convert_to_json_serializable(obj: Any) -> Any:
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {key: convert_to_json_serializable(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_to_json_serializable(item) for item in obj]
    elif isinstance(obj, (int, float, str, bool, type(None))):
        return obj
    else:
        return str(obj)


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_pdf>", file=sys.stderr)
        sys.exit(1)
    
    pdf_path = Path(sys.argv[1])
    
    if not pdf_path.exists():
        print(f"Error: File not found: {pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    if not pdf_path.is_file():
        print(f"Error: Path is not a file: {pdf_path}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Extracting text from: {pdf_path}", file=sys.stderr)
    try:
        text = extract_text(str(pdf_path))
    except Exception as e:
        print(f"Error: Failed to extract text from PDF: {e}", file=sys.stderr)
        sys.exit(1)
    
    if not text or len(text.strip()) == 0:
        print("Error: No text could be extracted from the PDF.", file=sys.stderr)
        sys.exit(1)
    
    print("Detecting credit card issuer...", file=sys.stderr)
    parser = ParserFactory.get_parser(text)
    
    if parser is None:
        supported_issuers = ParserFactory.get_supported_issuers()
        result = {
            "error": "Unsupported issuer",
            "message": "Could not detect a supported credit card issuer in the statement.",
            "supported_issuers": supported_issuers,
            "pdf_path": str(pdf_path),
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    
    print(f"Parsing statement with {parser.__class__.__name__}...", file=sys.stderr)
    try:
        extracted_data = parser.extract(text)
    except Exception as e:
        result = {
            "error": "Parsing failed",
            "message": f"An error occurred while parsing the statement: {str(e)}",
            "parser": parser.__class__.__name__,
            "pdf_path": str(pdf_path),
        }
        print(json.dumps(result, indent=2))
        sys.exit(1)
    
    result = {
        "success": True,
        "parser": parser.__class__.__name__,
        "pdf_path": str(pdf_path),
        "extracted_data": extracted_data,
    }
    
    json_result = convert_to_json_serializable(result)
    print(json.dumps(json_result, indent=2))


if __name__ == "__main__":
    main()