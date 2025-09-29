import random
import string
from typing import List
from .base_generator import BaseGenerator, GenerationConstraints


class RuleGenerator(BaseGenerator):
    def __init__(self, data_type: str):
        super().__init__(data_type)
    
    def generate_batch(self, count: int, 
                      constraints: GenerationConstraints) -> List[str]:
        results = []
        
        for _ in range(count):
            if self.data_type == "phone":
                result = self.generate_phone(constraints)
            elif self.data_type == "amount":
                result = self.generate_amount(constraints)
            elif self.data_type == "number":
                result = self.generate_number(constraints)
            elif self.data_type == "email":
                result = self.generate_email(constraints)
            elif self.data_type == "code":
                result = self.generate_code(constraints)
            else:
                result = self.generate_generic(constraints)
            
            results.append(result)
        
        return results
    
    def generate_phone(self, constraints: GenerationConstraints) -> str:
        if constraints.language == "ja":
            # 日本电话号码格式
            patterns = [
                "03-{}-{}".format(
                    ''.join([str(random.randint(0, 9)) for _ in range(4)]),
                    ''.join([str(random.randint(0, 9)) for _ in range(4)])
                ),
                "090-{}-{}".format(
                    ''.join([str(random.randint(0, 9)) for _ in range(4)]),
                    ''.join([str(random.randint(0, 9)) for _ in range(4)])
                )
            ]
        else:
            # 通用电话号码格式
            patterns = [
                "+86-138-{}-{}".format(
                    ''.join([str(random.randint(0, 9)) for _ in range(4)]),
                    ''.join([str(random.randint(0, 9)) for _ in range(4)])
                )
            ]
        
        result = random.choice(patterns)
        
        # 调整长度
        if len(result) > constraints.max_length:
            result = result[:constraints.max_length]
        elif len(result) < constraints.min_length:
            result = result + '0' * (constraints.min_length - len(result))
        
        return result
    
    def generate_amount(self, constraints: GenerationConstraints) -> str:
        # 生成金额
        if constraints.examples:
            # 基于示例范围
            amounts = []
            for ex in constraints.examples:
                try:
                    # 提取数字
                    import re
                    numbers = re.findall(r'\d+', ex.replace(',', ''))
                    if numbers:
                        amounts.append(int(numbers[0]))
                except:
                    continue
            
            if amounts:
                min_amt = min(amounts) // 2
                max_amt = max(amounts) * 2
            else:
                min_amt, max_amt = 1000, 100000
        else:
            min_amt, max_amt = 1000, 100000
        
        amount = random.randint(min_amt, max_amt)
        
        # 格式化
        if constraints.language == "ja":
            result = f"¥{amount:,}"
        else:
            result = f"¥{amount:,}"
        
        return result
    
    def generate_number(self, constraints: GenerationConstraints) -> str:
        # 生成数字
        if constraints.min_length == constraints.max_length:
            digit_count = constraints.min_length
        else:
            digit_count = random.randint(constraints.min_length, constraints.max_length)
        
        # 确保至少有1位数字
        digit_count = max(1, digit_count)
        
        number = ''.join([str(random.randint(0, 9)) for _ in range(digit_count)])
        
        # 避免全零
        if number == '0' * digit_count and digit_count > 1:
            number = '1' + '0' * (digit_count - 1)
        
        return number
    
    def generate_email(self, constraints: GenerationConstraints) -> str:
        domains = ['gmail.com', 'yahoo.com', 'example.com', 'test.co.jp']
        
        username_len = max(3, constraints.max_length - 15)  # 为域名预留空间
        username = ''.join(random.choices(string.ascii_lowercase + string.digits, k=username_len))
        
        domain = random.choice(domains)
        return f"{username}@{domain}"
    
    def generate_code(self, constraints: GenerationConstraints) -> str:
        # 生成编码
        length = random.randint(constraints.min_length, constraints.max_length)
        chars = string.ascii_uppercase + string.digits
        
        return ''.join(random.choices(chars, k=length))
    
    def generate_generic(self, constraints: GenerationConstraints) -> str:
        # 通用生成器
        length = random.randint(constraints.min_length, constraints.max_length)
        
        if constraints.language == "ja":
            # 简化：使用ASCII字符代替
            chars = string.ascii_letters + string.digits
        else:
            chars = string.ascii_letters + string.digits
        
        return ''.join(random.choices(chars, k=length))