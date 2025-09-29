import random
import re
from typing import List
from ..rule_generator import RuleGenerator
from ..base_generator import GenerationConstraints


class AmountGenerator(RuleGenerator):
    def __init__(self):
        super().__init__("amount")
    
    def extract_amount_from_examples(self, examples: List[str]) -> List[int]:
        amounts = []
        for example in examples:
            # 提取数字部分
            numbers = re.findall(r'[\d,]+', example.replace('¥', '').replace('$', '').replace('€', ''))
            for num_str in numbers:
                try:
                    # 移除逗号并转换为整数
                    amount = int(num_str.replace(',', ''))
                    amounts.append(amount)
                except ValueError:
                    continue
        return amounts
    
    def determine_amount_range(self, constraints: GenerationConstraints) -> tuple:
        if constraints.examples:
            amounts = self.extract_amount_from_examples(constraints.examples)
            if amounts:
                min_amount = min(amounts)
                max_amount = max(amounts)
                # 扩展范围以增加变化
                range_min = max(1, min_amount // 2)
                range_max = max_amount * 2
                return range_min, range_max
        
        # 默认范围
        return 100, 100000
    
    def format_amount(self, amount: int, constraints: GenerationConstraints) -> str:
        # 根据语言和格式偏好格式化金额
        if constraints.language == "ja":
            # 日语格式：¥1,000
            formatted = f"¥{amount:,}"
        elif constraints.language == "zh-cn":
            # 中文格式：¥1,000 或 1,000元
            if random.choice([True, False]):
                formatted = f"¥{amount:,}"
            else:
                formatted = f"{amount:,}元"
        else:
            # 英文格式：$1,000
            formatted = f"${amount:,}"
        
        return formatted
    
    def adjust_for_constraints(self, formatted_amount: str, 
                             constraints: GenerationConstraints) -> str:
        # 如果格式化后的长度超出限制，尝试简化格式
        if len(formatted_amount) > constraints.max_length:
            # 移除货币符号
            clean_amount = re.sub(r'[¥$€元]', '', formatted_amount)
            if len(clean_amount) <= constraints.max_length:
                return clean_amount
            
            # 移除千位分隔符
            no_comma = clean_amount.replace(',', '')
            if len(no_comma) <= constraints.max_length:
                return no_comma
            
            # 最后手段：截断
            return formatted_amount[:constraints.max_length]
        
        return formatted_amount
    
    def generate_batch(self, count: int, 
                      constraints: GenerationConstraints) -> List[str]:
        min_amount, max_amount = self.determine_amount_range(constraints)
        results = []
        
        for _ in range(count):
            # 生成随机金额
            if min_amount == max_amount:
                amount = min_amount
            else:
                amount = random.randint(min_amount, max_amount)
            
            # 添加一些常见的金额模式
            patterns = [
                amount,  # 原始金额
                amount // 100 * 100,  # 整百
                amount // 1000 * 1000,  # 整千
            ]
            
            # 根据金额大小选择合适的模式
            if amount > 10000:
                chosen_amount = random.choice([amount, amount // 1000 * 1000])
            elif amount > 1000:
                chosen_amount = random.choice([amount, amount // 100 * 100])
            else:
                chosen_amount = amount
            
            # 格式化金额
            formatted = self.format_amount(chosen_amount, constraints)
            
            # 调整以符合长度约束
            final_amount = self.adjust_for_constraints(formatted, constraints)
            
            results.append(final_amount)
        
        return results
    
    def generate_decimal_amount(self, constraints: GenerationConstraints) -> str:
        min_amount, max_amount = self.determine_amount_range(constraints)
        
        # 生成带小数的金额
        integer_part = random.randint(min_amount // 100, max_amount // 100)
        decimal_part = random.randint(0, 99)
        
        amount_str = f"{integer_part}.{decimal_part:02d}"
        
        if constraints.language == "ja":
            return f"¥{amount_str}"
        elif constraints.language == "zh-cn":
            return f"{amount_str}元"
        else:
            return f"${amount_str}"