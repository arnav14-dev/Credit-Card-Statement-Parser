from typing import Optional, Type, Dict, List

from .base_parser import BaseStatementParser
from .hdfc_parser import HDFCParser
from .icici_parser import ICICIParser
from .sbi_parser import SBIParser
from .axis_parser import AxisParser
from .kotak_parser import KotakParser

class ParserFactory:
    _PARSER_REGISTRY: Dict[Type[BaseStatementParser], List[str]] = {
        HDFCParser: [
            'HDFC Bank',
            'HDFC BANK',
            'HDFC Credit Card',
            'HDFC Bank Credit Card',
            'HDFC Bank Limited',
            'HDFC Bank Statement',
            'HDFC Card Statement',
        ],
        ICICIParser: [
            'ICICI Bank',
            'ICICI BANK',
            'ICICI Credit Card',
            'ICICI Bank Credit Card',
            'ICICI Bank Limited',
            'ICICI Bank Statement',
            'ICICI Card Statement',
        ],
        SBIParser: [
            'State Bank of India',
            'SBI',
            'SBI Bank',
            'SBI Credit Card',
            'SBI Card',
            'SBI Bank Statement',
            'SBI Card Statement',
        ],
        AxisParser: [
            'Axis Bank',
            'AXIS BANK',
            'Axis Credit Card',
            'Axis Bank Credit Card',
            'Axis Bank Limited',
            'Axis Bank Statement',
            'Axis Card Statement',
        ],
        KotakParser: [
            'Kotak Mahindra Bank',
            'Kotak Bank',
            'KOTAK',
            'Kotak Credit Card',
            'Kotak Mahindra',
            'Kotak Bank Statement',
            'Kotak Card Statement',
        ],
    }
    
    @classmethod
    def detect_issuer(cls, text: str) -> Optional[Type[BaseStatementParser]]:
        if not text or len(text.strip()) == 0:
            return None
        text_lower = text.lower()
        
        for parser_class, keywords in cls._PARSER_REGISTRY.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    return parser_class
        
        return None
    
    @classmethod
    def get_parser(cls, text: str) -> Optional[BaseStatementParser]:
        parser_class = cls.detect_issuer(text)
        
        if parser_class is None:
            return None
        
        return parser_class()
    
    @classmethod
    def register_parser(cls, parser_class: Type[BaseStatementParser], keywords: List[str]) -> None:
        cls._PARSER_REGISTRY[parser_class] = keywords
    
    @classmethod
    def get_supported_issuers(cls) -> List[str]:
        return [parser_class.__name__ for parser_class in cls._PARSER_REGISTRY.keys()]