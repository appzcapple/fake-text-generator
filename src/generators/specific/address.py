from typing import List
from ..llm_generator import LLMGenerator
from ..base_generator import GenerationConstraints


class AddressGenerator(LLMGenerator):
    def __init__(self, api_manager):
        super().__init__("address", api_manager)
    
    def create_prompt(self, count: int, constraints: GenerationConstraints) -> str:
        examples_str = "、".join(constraints.examples[:3]) if constraints.examples else ""
        
        if constraints.language == "ja":
            prompt = f"生成{count}个日本地址，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考格式：{examples_str}"
            prompt += "。只输出地址，每行一个，格式：都道府县+市区町村+番地"
        elif constraints.language == "zh-cn":
            prompt = f"生成{count}个中国地址，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考格式：{examples_str}"
            prompt += "。只输出地址，每行一个，格式：省市区+街道+门牌号"
        else:
            prompt = f"Generate {count} addresses, {constraints.min_length}-{constraints.max_length} characters"
            if examples_str:
                prompt += f", similar format to: {examples_str}"
            prompt += ". One per line, format: Street + Number + City"
        
        return prompt