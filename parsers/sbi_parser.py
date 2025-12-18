import re
from datetime import datetime
from typing import Dict, Optional
from .base_parser import BaseStatementParser

class SBIParser(BaseStatementParser):
    def extract(self, text: str) -> Dict:
        result = {
            'issuer': 'SBI',
            'card_last_4_digits': None,
            'billing_cycle': None,
            'total_amount_due': None,
            'payment_due_date': None,
            'credit_limit': None,
        }
        
        result['card_last_4_digits'] = self._extract_card_last_4_digits(text)
        result['billing_cycle'] = self._extract_billing_cycle(text)
        result['total_amount_due'] = self._extract_total_amount_due(text)
        result['payment_due_date'] = self._extract_payment_due_date(text)
        result['credit_limit'] = self._extract_credit_limit(text)
        
        return result
    
    def _extract_card_last_4_digits(self, text: str) -> Optional[str]:
        pattern1 = r'Credit\s+Card\s+Number[:\s]*\s*[X*]{4}\s+[X*]{4}\s+[X*]{4}\s+[X*]{2}(\d{2})'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        pattern1b = r'Card\s+Number[:\s]*\s*[X*]{4}\s+[X*]{4}\s+[X*]{4}\s+[X*]{2}(\d{2})'
        match = re.search(pattern1b, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        pattern2 = r'Card\s+Number\s*:\s*.*?(\d{4})\b'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        pattern3 = r'(?:[X*]{4}\s+){3}(\d{4})'
        match = re.search(pattern3, text)
        if match:
            return match.group(1)
        
        pattern4 = r'(?:Card\s+)?(?:ending\s+(?:with|in)[:\s]+)(\d{2,4})'
        match = re.search(pattern4, text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        return None
    
    def _extract_billing_cycle(self, text: str) -> Optional[str]:
        pattern1 = r'Statement\s+Period[:\s]+(\d{1,2}\s+\w{3}\s+\d{2})\s+to\s+(\d{1,2}\s+\w{3}\s+\d{2})'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            start = match.group(1)
            end = match.group(2)
            return f"{start} to {end}"
        
        pattern2 = r'Statement\s+Period[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+(?:to|-)\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        pattern3 = r'Billing\s+Period[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+(?:to|-)\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        pattern4 = r'From\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})\s+To\s+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern4, text, re.IGNORECASE)
        if match:
            return f"{match.group(1)} to {match.group(2)}"
        
        return None
    
    def _extract_total_amount_due(self, text: str) -> Optional[float]:
        pattern1 = r'\*?Total\s+Amount\s+Due[^(]*\([^)]*\)[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        pattern1b = r'Total\s+Amount\s+Due[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern1b, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        lines = text.split('\n')
        for i in range(len(lines)):
            line = lines[i]
            if '*Total Amount Due' in line or ('Total Amount Due' in line and 'TAD' in line):
                for j in range(i + 1, min(i + 5, len(lines))):
                    next_line = lines[j]
                    amount_match = re.search(r'([\d,]+\.?\d{2})', next_line)
                    if amount_match:
                        amount_str = amount_match.group(1).replace(',', '')
                        try:
                            amount = float(amount_str)
                            if amount > 100:
                                return amount
                        except ValueError:
                            pass
                break
        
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
        pattern1 = r'Payment\s+Due\s+Date[:\s]+(\d{1,2}\s+\w{3}\s+\d{4})'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            parsed = self._parse_date(date_str)
            if parsed:
                return parsed
        
        pattern2 = r'Due\s+Date[:\s]+(\d{1,2}\s+\w{3}\s+\d{4}|\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            parsed = self._parse_date(date_str)
            if parsed:
                return parsed
        
        lines = text.split('\n')
        for i in range(len(lines)):
            line = lines[i]
            if 'Payment Due Date' in line and 'Available Credit Limit' in line:
                if i + 1 < len(lines):
                    next_line = lines[i + 1]
                    date_match = re.search(r'(\d{1,2}\s+\w{3}\s+\d{4})', next_line)
                    if date_match:
                        date_str = date_match.group(1)
                        parsed = self._parse_date(date_str)
                        if parsed:
                            return parsed
                break
        
        return None
    
    def _extract_credit_limit(self, text: str) -> Optional[float]:
        pattern1 = r'Credit\s+Limit[^(]*\([^)]*\)[^(]*\([^)]*\)[:\s]+([\d,]+\.?\d*)'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        pattern2 = r'Credit\s+Limit[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1).replace(',', '')
            try:
                return float(amount_str)
            except ValueError:
                pass
        
        lines = text.split('\n')
        for i in range(len(lines)):
            line = lines[i]
            if 'Credit Limit' in line and 'including cash' in line.lower():
                for j in range(i + 1, min(i + 3, len(lines))):
                    next_line = lines[j]
                    amount_match = re.search(r'([\d,]+\.?\d{2})', next_line)
                    if amount_match:
                        amount_str = amount_match.group(1).replace(',', '')
                        try:
                            amount = float(amount_str)
                            if amount >= 1000 and amount <= 10000000:
                                return amount
                        except ValueError:
                            pass
                break
        
        return None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        date_str = date_str.strip()
        
        formats = [
            '%d %b %Y',
            '%d %B %Y',
            '%d-%b-%Y',
            '%d/%b/%Y',
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%d-%B-%Y',
            '%d/%B/%Y',
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        return None