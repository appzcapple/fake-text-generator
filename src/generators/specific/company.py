from typing import List
from ..llm_generator import LLMGenerator
from ..base_generator import GenerationConstraints


class CompanyGenerator(LLMGenerator):
    def __init__(self, api_manager):
        super().__init__("companyName", api_manager)
    
    def create_prompt(self, count: int, constraints: GenerationConstraints) -> str:
        examples_str = "、".join(constraints.examples[:3]) if constraints.examples else ""
        
        if constraints.language == "ja":
            prompt = f"生成{count}个日本公司名称，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考风格：{examples_str}"
            prompt += "。只输出公司名，每行一个，包含株式会社、有限会社等后缀"
        elif constraints.language == "zh-cn":
            prompt = f"生成{count}个中国公司名称，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考风格：{examples_str}"
            prompt += "。只输出公司名，每行一个，包含有限公司、集团等后缀"
        else:
            prompt = f"Generate {count} company names, {constraints.min_length}-{constraints.max_length} characters"
            if examples_str:
                prompt += f", similar to: {examples_str}"
            prompt += ". One per line, include Corp, Ltd, Inc suffixes"
        
        return prompt