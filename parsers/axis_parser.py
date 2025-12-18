import re
from datetime import datetime
from typing import Dict, Optional

from .base_parser import BaseStatementParser


class AxisParser(BaseStatementParser):
    def extract(self, text: str) -> Dict:
        result = {
            'issuer': 'AXIS',
            'card_last_4_digits': None,
            'billing_cycle': None,
            'total_amount_due': None,
            'payment_due_date': None,
        }
        
        result['card_last_4_digits'] = self._extract_card_last_4_digits(text)
        result['billing_cycle'] = self._extract_billing_cycle(text)
        result['total_amount_due'] = self._extract_total_amount_due(text)
        result['payment_due_date'] = self._extract_payment_due_date(text)
        
        return result
    
    def _extract_card_last_4_digits(self, text: str) -> Optional[str]:
        pattern1 = r'Card\s+Number\s*:\s*.*?(\d{4})\b'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        pattern2 = r'(?:Credit\s+)?Card\s+No[:\s]+(?:[X*]{4}\s+){3}(\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        pattern3 = r'(?:[X*]{4}\s+){3}(\d{4})'
        match = re.search(pattern3, text)
        if match:
            return match.group(1)
        
        pattern4 = r'(?:Card\s+)?(?:ending\s+(?:with|in)[:\s]+)(\d{4})'
        match = re.search(pattern4, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        return None
    
    def _extract_billing_cycle(self, text: str) -> Optional[str]:
        pattern1 = r'Statement\s+Period[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+(?:to|-)\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        pattern2 = r'Billing\s+Period[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+(?:to|-)\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        pattern3 = r'From\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+To\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        return None
    
    def _extract_total_amount_due(self, text: str) -> Optional[float]:
        pattern1 = r'Total\s+Amount\s+Due[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        pattern2 = r'Outstanding\s+Balance[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        pattern3 = r'Total\s+Outstanding[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        return None
    
    def _extract_payment_due_date(self, text: str) -> Optional[datetime]:
        due_date_keywords = [
            r'Payment\s+Due\s+Date[:\s]+',
            r'Due\s+Date[:\s]+',
            r'Pay\s+by[:\s]+',
            r'Payment\s+Date[:\s]+',
        ]
        
        for keyword_pattern in due_date_keywords:
            pattern = keyword_pattern + r'(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                date_str = match.group(1)
                parsed_date = self._parse_date(date_str)
                if parsed_date:
                    return parsed_date
        
        return None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        date_str = date_str.strip()
        
        formats = [
            '%d-%b-%Y',      # 15-Jan-2024
            '%d/%b/%Y',      # 15/Jan/2024
            '%d-%m-%Y',      # 15-01-2024
            '%d/%m/%Y',      # 15/01/2024
            '%d-%B-%Y',      # 15-January-2024
            '%d/%B/%Y',      # 15/January/2024
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return None

