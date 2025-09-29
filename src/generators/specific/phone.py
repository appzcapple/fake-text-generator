import random
from typing import List
from ..rule_generator import RuleGenerator
from ..base_generator import GenerationConstraints


class PhoneGenerator(RuleGenerator):
    def __init__(self):
        super().__init__("phone")
    
    def generate_japanese_phone(self, constraints: GenerationConstraints) -> str:
        patterns = [
            # 固定电话
            "03-{}-{}",
            "06-{}-{}",
            "052-{}-{}",
            # 手机号码
            "090-{}-{}",
            "080-{}-{}",
            "070-{}-{}"
        ]
        
        pattern = random.choice(patterns)
        
        if "03-" in pattern or "06-" in pattern:
            # 固定电话格式
            part1 = ''.join([str(random.randint(0, 9)) for _ in range(4)])
            part2 = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        else:
            # 手机号码格式
            part1 = ''.join([str(random.randint(0, 9)) for _ in range(4)])
            part2 = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        
        result = pattern.format(part1, part2)
        
        # 调整长度
        if len(result) > constraints.max_length:
            # 移除分隔符
            result = result.replace("-", "")
            if len(result) > constraints.max_length:
                result = result[:constraints.max_length]
        
        return result
    
    def generate_chinese_phone(self, constraints: GenerationConstraints) -> str:
        # 中国手机号码格式
        prefixes = ["138", "139", "150", "151", "152", "158", "159", 
                   "188", "187", "186", "185", "182", "183"]
        
        prefix = random.choice(prefixes)
        suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        
        result = prefix + suffix
        
        # 添加分隔符
        formatted = f"{result[:3]}-{result[3:7]}-{result[7:]}"
        
        if len(formatted) <= constraints.max_length:
            result = formatted
        
        return result
    
    def generate_international_phone(self, constraints: GenerationConstraints) -> str:
        country_codes = ["+1", "+44", "+49", "+33", "+81", "+86"]
        code = random.choice(country_codes)
        
        # 生成号码部分
        number_length = min(10, constraints.max_length - len(code) - 1)
        number = ''.join([str(random.randint(0, 9)) for _ in range(number_length)])
        
        # 格式化
        if len(number) >= 6:
            result = f"{code}-{number[:3]}-{number[3:]}"
        else:
            result = f"{code}-{number}"
        
        return result
    
    def generate_batch(self, count: int, 
                      constraints: GenerationConstraints) -> List[str]:
        results = []
        
        for _ in range(count):
            if constraints.language == "ja":
                result = self.generate_japanese_phone(constraints)
            elif constraints.language == "zh-cn":
                result = self.generate_chinese_phone(constraints)
            else:
                result = self.generate_international_phone(constraints)
            
            # 确保长度符合要求
            if len(result) < constraints.min_length:
                result = result + '0' * (constraints.min_length - len(result))
            elif len(result) > constraints.max_length:
                result = result[:constraints.max_length]
            
            results.append(result)
        
        return results