import re
from datetime import datetime
from dateutil.relativedelta import relativedelta
from typing import Dict, Optional

from .base_parser import BaseStatementParser


class HDFCParser(BaseStatementParser):
    def extract(self, text: str) -> Dict:
        result = {
            'issuer': 'HDFC',
            'card_last_4_digits': None,
            'billing_cycle': None,
            'total_amount_due': None,
            'payment_due_date': None,
        }
        
        card_digits = self._extract_card_last_4_digits(text)
        result['card_last_4_digits'] = card_digits
        
        billing = self._extract_billing_cycle(text)
        result['billing_cycle'] = billing
        
        amount = self._extract_total_amount_due(text)
        result['total_amount_due'] = amount
        
        due_date = self._extract_payment_due_date(text)
        result['payment_due_date'] = due_date
        
        return result
    
    def _extract_card_last_4_digits(self, text: str) -> Optional[str]:
        pattern1 = r'\d{4}\s+\d{2}[X*]{2}\s+[X*]{4}\s+(\d{4})'
        match = re.search(pattern1, text)
        if match:
            digits = match.group(1)
            return digits

        pattern2 = r'[X*]{4}\s+[X*]{4}\s+[X*]{4}\s+(\d{4})'
        match = re.search(pattern2, text)
        if match:
            digits = match.group(1)
            return digits

        pattern3 = r'Card\s+ending\s+in\s+(\d{4})'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            digits = match.group(1)
            return digits
        
        pattern3b = r'Card\s+ending\s+with\s+(\d{4})'
        match = re.search(pattern3b, text, re.IGNORECASE)
        if match:
            digits = match.group(1)
            return digits

        pattern4 = r'\b\d{12}(\d{4})\b'
        match = re.search(pattern4, text)
        if match:
            digits = match.group(1)
            return digits

        pattern5 = r'Card\s+No[:\s]+(\d{4})'
        match = re.search(pattern5, text, re.IGNORECASE)
        if match:
            digits = match.group(1)
            return digits
        
        pattern5b = r'Card\s+Number[:\s]+(\d{4})'
        match = re.search(pattern5b, text, re.IGNORECASE)
        if match:
            digits = match.group(1)
            return digits

        return None
    
    def _extract_billing_cycle(self, text: str) -> Optional[str]:
        pattern = r'Statement\s+Date\s*[:\s]+\s*(\d{2}/\d{2}/\d{4})'
        match = re.search(pattern, text, re.IGNORECASE)
        
        if match:
            date_str = match.group(1)
            try:
                end_date = datetime.strptime(date_str, '%d/%m/%Y')
                start_date = end_date - relativedelta(months=1)
                start_str = start_date.strftime('%d/%m/%Y')
                end_str = end_date.strftime('%d/%m/%Y')
                return f"{start_str} to {end_str}"
            except:
                pass

        pattern2 = r'From\s+(\d{1,2}[-/]\w{3,}[-/]\d{4})\s+To\s+(\d{1,2}[-/]\w{3,}[-/]\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            start = match.group(1)
            end = match.group(2)
            return f"{start} to {end}"
        
        pattern3 = r'Billing\s+Period[:\s]+(\d{1,2}[-/]\w{3,}[-/]\d{4})\s+to\s+(\d{1,2}[-/]\w{3,}[-/]\d{4})'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            start = match.group(1)
            end = match.group(2)
            return f"{start} to {end}"
        
        pattern3b = r'Statement\s+Period[:\s]+(\d{1,2}[-/]\w{3,}[-/]\d{4})\s+to\s+(\d{1,2}[-/]\w{3,}[-/]\d{4})'
        match = re.search(pattern3b, text, re.IGNORECASE)
        if match:
            start = match.group(1)
            end = match.group(2)
            return f"{start} to {end}"
        
        pattern4 = r'(\d{1,2}/\d{1,2}/\d{4})\s+to\s+(\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern4, text)
        if match:
            start = match.group(1)
            end = match.group(2)
            return f"{start} to {end}"
        
        return None
    
    def _extract_total_amount_due(self, text: str) -> Optional[float]:
        pattern1 = r'Total\s+Dues[:\s]+(?:₹|Rs\.?|INR\s+)?([\d,]+\.?\d*)'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            amount_str = match.group(1)
            amount_str = amount_str.replace(',', '')
            try:
                return float(amount_str)
            except:
                pass

        lines = text.split('\n')
        for i in range(len(lines)):
            line = lines[i]
            if 'Payment Due Date' in line and 'Total Dues' in line:
                for j in range(i + 1, min(i + 5, len(lines))):
                    next_line = lines[j]
                    pattern = r'(\d{2}/\d{2}/\d{4})\s+([\d,]+\.?\d{2})\s+([\d,]+\.?\d{2})'
                    match = re.search(pattern, next_line)
                    if match:
                        amount_str = match.group(2)
                        amount_str = amount_str.replace(',', '')
                        try:
                            return float(amount_str)
                        except:
                            pass
                break

        for i in range(len(lines)):
            line = lines[i]
            if re.search(r'^Total\s+Dues$', line, re.IGNORECASE):
                amount_match = re.search(r'([\d,]+\.?\d{2})', line)
                if amount_match:
                    amount_str = amount_match.group(1)
                    amount_str = amount_str.replace(',', '')
                    try:
                        return float(amount_str)
                    except:
                        pass
                for j in range(i + 1, min(i + 3, len(lines))):
                    next_line = lines[j]
                    amount_match = re.search(r'([\d,]+\.?\d{2})\s*$', next_line)
                    if amount_match:
                        amount_str = amount_match.group(1)
                        amount_str = amount_str.replace(',', '')
                        try:
                            return float(amount_str)
                        except:
                            pass
                break

        return None
    
    def _extract_payment_due_date(self, text: str) -> Optional[datetime]:
        pattern1 = r'Payment\s+Due\s+Date[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern1, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            parsed = self._parse_date(date_str)
            if parsed:
                return parsed
        
        pattern2 = r'Due\s+Date[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern2, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            parsed = self._parse_date(date_str)
            if parsed:
                return parsed
        
        pattern3 = r'Pay\s+by[:\s]+(\d{1,2}[-/]\w{3}[-/]\d{4}|\d{1,2}/\d{1,2}/\d{4})'
        match = re.search(pattern3, text, re.IGNORECASE)
        if match:
            date_str = match.group(1)
            parsed = self._parse_date(date_str)
            if parsed:
                return parsed

        lines = text.split('\n')
        for i in range(len(lines)):
            line = lines[i]
            if 'Payment Due Date' in line and 'Total Dues' in line:
                for j in range(i + 1, min(i + 5, len(lines))):
                    next_line = lines[j]
                    date_match = re.search(r'(\d{2}/\d{2}/\d{4})', next_line)
                    if date_match:
                        date_str = date_match.group(1)
                        parsed = self._parse_date(date_str)
                        if parsed:
                            return parsed
                break
        
        return None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        date_str = date_str.strip()
        try:
            return datetime.strptime(date_str, '%d-%b-%Y')
        except:
            pass
        try:
            return datetime.strptime(date_str, '%d/%b/%Y')
        except:
            pass
        try:
            return datetime.strptime(date_str, '%d-%m-%Y')
        except:
            pass
        try:
            return datetime.strptime(date_str, '%d/%m/%Y')
        except:
            pass
        try:
            return datetime.strptime(date_str, '%d-%B-%Y')
        except:
            pass
        try:
            return datetime.strptime(date_str, '%d/%B/%Y')
        except:
            pass
        
        return None