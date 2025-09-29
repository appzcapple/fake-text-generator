from typing import List, Dict, Any, Optional
from collections import defaultdict

from .api_manager import APIManager
from ..generators.llm_generator import LLMGenerator
from ..generators.rule_generator import RuleGenerator
from ..generators.specific.company import CompanyGenerator
from ..generators.specific.address import AddressGenerator
from ..generators.specific.phone import PhoneGenerator
from ..generators.specific.amount import AmountGenerator
from ..generators.base_generator import GenerationConstraints

from ..utils.text_analyzer import TextAnalyzer
from ..utils.deduplicator import Deduplicator
from ..utils.length_controller import LengthController


class FakeDataAgent:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_manager = APIManager(api_key, base_url)
        self.text_analyzer = TextAnalyzer()
        self.deduplicator = Deduplicator()
        self.length_controller = LengthController()
        
        # 初始化生成器
        self.generators = {}
        self._init_generators()
    
    def _init_generators(self):
        # LLM基础生成器
        self.generators['companyName'] = CompanyGenerator(self.api_manager)
        self.generators['address'] = AddressGenerator(self.api_manager)
        self.generators['personName'] = LLMGenerator('personName', self.api_manager)
        
        # 规则基础生成器
        self.generators['phone'] = PhoneGenerator()
        self.generators['amount'] = AmountGenerator()
        self.generators['number'] = RuleGenerator('number')
        self.generators['email'] = RuleGenerator('email')
        self.generators['code'] = RuleGenerator('code')
    
    def group_data_by_type(self, input_data: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
        grouped = defaultdict(list)
        
        for item in input_data:
            data_type = item.get('type', 'unknown')
            grouped[data_type].append(item)
        
        return dict(grouped)
    
    def create_constraints_for_type(self, type_data: List[Dict[str, Any]]) -> GenerationConstraints:
        examples = [item.get('text', '') for item in type_data if item.get('text')]
        
        # 使用文本分析器分析例子
        if examples:
            analysis = self.text_analyzer.analyze_text_batch(examples)
            constraints = GenerationConstraints(
                language=analysis['language'],
                min_length=max(1, int(analysis['min_length'] * 0.8)),
                max_length=min(100, int(analysis['max_length'] * 1.2)),
                examples=examples
            )
        else:
            constraints = GenerationConstraints()
        
        return constraints
    
    def generate_for_type(self, data_type: str, count: int, 
                         constraints: GenerationConstraints) -> List[str]:
        # 获取对应的生成器
        generator = self.generators.get(data_type)
        
        if not generator:
            # 如果没有专用生成器，使用通用LLM生成器
            generator = LLMGenerator(data_type, self.api_manager)
        
        # 生成数据
        raw_results = generator.generate_batch(count, constraints)
        
        # 去重处理
        unique_results = self.deduplicator.filter_duplicates(raw_results, data_type)
        
        # 如果去重后数量不足，再生成一些
        if len(unique_results) < count:
            additional_count = count - len(unique_results)
            additional_results = generator.generate_batch(additional_count, constraints)
            additional_unique = self.deduplicator.filter_duplicates(additional_results, data_type)
            unique_results.extend(additional_unique)
        
        # 长度调整
        adjusted_results = []
        for result in unique_results[:count]:
            adjusted = self.length_controller.adjust_text_length(
                result, constraints.min_length, constraints.max_length
            )
            adjusted_results.append(adjusted)
        
        # 确保数量足够
        while len(adjusted_results) < count:
            adjusted_results.append("")
        
        return adjusted_results[:count]
    
    def generate_fake_data(self, input_data: List[Dict[str, Any]], 
                          generate_num: int) -> List[Dict[str, str]]:
        # 按类型分组
        grouped_data = self.group_data_by_type(input_data)
        
        # 为每个类型创建约束条件
        type_constraints = {}
        for data_type, type_items in grouped_data.items():
            type_constraints[data_type] = self.create_constraints_for_type(type_items)
        
        # 生成各类型数据
        generated_data = {}
        for data_type, constraints in type_constraints.items():
            try:
                results = self.generate_for_type(data_type, generate_num, constraints)
                generated_data[data_type] = results
            except Exception as e:
                print(f"Error generating data for type {data_type}: {e}")
                generated_data[data_type] = [""] * generate_num
        
        # 格式化输出
        output_data = []
        for i in range(generate_num):
            item = {}
            for data_type in type_constraints.keys():
                item[data_type] = generated_data[data_type][i] if i < len(generated_data[data_type]) else ""
            output_data.append(item)
        
        return output_data
    
    def batch_generate_with_validation(self, input_data: List[Dict[str, Any]], 
                                      generate_num: int,
                                      validation_callback=None) -> List[Dict[str, str]]:
        """带验证的批量生成"""
        results = self.generate_fake_data(input_data, generate_num)
        
        if validation_callback:
            # 如果提供了验证函数，进行验证
            valid_results = []
            for result in results:
                if validation_callback(result):
                    valid_results.append(result)
            
            # 如果验证通过的结果不够，继续生成
            while len(valid_results) < generate_num:
                additional_needed = generate_num - len(valid_results)
                additional_batch = min(additional_needed * 2, 50)  # 生成额外的数量
                
                additional_results = self.generate_fake_data(input_data, additional_batch)
                
                for result in additional_results:
                    if validation_callback(result) and len(valid_results) < generate_num:
                        valid_results.append(result)
            
            return valid_results[:generate_num]
        
        return results
    
    def get_generation_stats(self) -> Dict[str, Any]:
        """获取生成统计信息"""
        stats = {
            'deduplicator_stats': {},
            'api_cache_size': len(self.api_manager.call_cache),
        }
        
        for data_type in self.generators.keys():
            stats['deduplicator_stats'][data_type] = self.deduplicator.get_unique_count(data_type)
        
        return stats
    
    def close(self):
        """清理资源"""
        self.api_manager.close()
    
    def clear_cache(self):
        """清理缓存"""
        self.deduplicator.clear_cache()
        self.api_manager.call_cache.clear()