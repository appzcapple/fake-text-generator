from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class GenerationConstraints:
    language: str = "ja"
    min_length: int = 1
    max_length: int = 50
    examples: List[str] = None
    
    def __post_init__(self):
        if self.examples is None:
            self.examples = []


class BaseGenerator(ABC):
    def __init__(self, data_type: str):
        self.data_type = data_type
    
    @abstractmethod
    def generate_batch(self, count: int, 
                      constraints: GenerationConstraints) -> List[str]:
        pass
    
    def analyze_examples(self, examples: List[str]) -> GenerationConstraints:
        if not examples:
            return GenerationConstraints()
        
        lengths = [len(text) for text in examples]
        min_length = min(lengths) if lengths else 1
        max_length = max(lengths) if lengths else 50
        
        # 语言检测会在text_analyzer中实现
        language = "ja"  # 默认日语
        
        return GenerationConstraints(
            language=language,
            min_length=max(1, min_length - 2),
            max_length=min(100, max_length + 2),
            examples=examples
        )