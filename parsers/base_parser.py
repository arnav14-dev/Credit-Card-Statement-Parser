from abc import ABC, abstractmethod
from typing import Dict


class BaseStatementParser(ABC):
    @abstractmethod
    def extract(self, text: str) -> Dict:
        pass
