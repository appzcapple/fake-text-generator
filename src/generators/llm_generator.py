from typing import List
from .base_generator import BaseGenerator, GenerationConstraints
from ..core.api_manager import APIManager


class LLMGenerator(BaseGenerator):
    def __init__(self, data_type: str, api_manager: APIManager):
        super().__init__(data_type)
        self.api_manager = api_manager
    
    def create_prompt(self, count: int, constraints: GenerationConstraints) -> str:
        examples_str = "、".join(constraints.examples[:3]) if constraints.examples else ""
        
        if self.data_type == "companyName":
            prompt = f"生成{count}个{constraints.language}公司名，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考：{examples_str}"
        elif self.data_type == "address":
            prompt = f"生成{count}个{constraints.language}地址，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考：{examples_str}"
        elif self.data_type == "personName":
            prompt = f"生成{count}个{constraints.language}人名，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考：{examples_str}"
        else:
            prompt = f"生成{count}个{self.data_type}类型的{constraints.language}文本，长度{constraints.min_length}-{constraints.max_length}字符"
            if examples_str:
                prompt += f"，参考：{examples_str}"
        
        return prompt
    
    def generate_batch(self, count: int, 
                      constraints: GenerationConstraints) -> List[str]:
        prompt = self.create_prompt(count, constraints)
        
        # 使用API管理器的批量生成方法
        results = self.api_manager.generate_batch_with_retry(
            prompt=prompt,
            count=count,
            max_tokens=200,
            temperature=0.8,
            batch_size=10
        )
        
        # 过滤和验证结果
        valid_results = []
        for result in results:
            if result and constraints.min_length <= len(result) <= constraints.max_length:
                valid_results.append(result)
        
        # 如果有效结果不够，添加空字符串
        while len(valid_results) < count:
            valid_results.append("")
        
        return valid_results[:count]