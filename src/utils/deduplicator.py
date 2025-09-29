from typing import List, Set, Dict
import hashlib
from difflib import SequenceMatcher


class Deduplicator:
    def __init__(self, similarity_threshold: float = 0.8):
        self.similarity_threshold = similarity_threshold
        self.seen_items: Dict[str, Set[str]] = {}  # 按类型分组存储
        self.hash_cache: Dict[str, str] = {}
    
    def calculate_hash(self, text: str) -> str:
        if text in self.hash_cache:
            return self.hash_cache[text]
        
        text_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
        self.hash_cache[text] = text_hash
        return text_hash
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        return SequenceMatcher(None, text1, text2).ratio()
    
    def is_duplicate(self, text: str, data_type: str) -> bool:
        if not text.strip():
            return True
        
        if data_type not in self.seen_items:
            self.seen_items[data_type] = set()
        
        # 精确匹配检查
        text_hash = self.calculate_hash(text)
        if text_hash in self.seen_items[data_type]:
            return True
        
        # 相似度检查（仅对文本类型，数字类型跳过）
        if data_type in ['companyName', 'address', 'personName']:
            for seen_hash in self.seen_items[data_type]:
                # 从缓存中找到对应文本进行相似度比较
                for cached_text, cached_hash in self.hash_cache.items():
                    if cached_hash == seen_hash:
                        similarity = self.calculate_similarity(text, cached_text)
                        if similarity >= self.similarity_threshold:
                            return True
                        break
        
        return False
    
    def add_item(self, text: str, data_type: str) -> bool:
        if self.is_duplicate(text, data_type):
            return False
        
        if data_type not in self.seen_items:
            self.seen_items[data_type] = set()
        
        text_hash = self.calculate_hash(text)
        self.seen_items[data_type].add(text_hash)
        return True
    
    def filter_duplicates(self, items: List[str], data_type: str) -> List[str]:
        unique_items = []
        
        for item in items:
            if not self.is_duplicate(item, data_type):
                self.add_item(item, data_type)
                unique_items.append(item)
        
        return unique_items
    
    def get_unique_count(self, data_type: str) -> int:
        return len(self.seen_items.get(data_type, set()))
    
    def clear_cache(self, data_type: str = None):
        if data_type:
            if data_type in self.seen_items:
                del self.seen_items[data_type]
        else:
            self.seen_items.clear()
            self.hash_cache.clear()
    
    def batch_deduplicate(self, items_by_type: Dict[str, List[str]]) -> Dict[str, List[str]]:
        result = {}
        
        for data_type, items in items_by_type.items():
            result[data_type] = self.filter_duplicates(items, data_type)
        
        return result
    
    def ensure_minimum_unique(self, items: List[str], data_type: str, 
                            min_count: int) -> List[str]:
        unique_items = self.filter_duplicates(items, data_type)
        
        if len(unique_items) < min_count:
            # 如果去重后数量不足，保留一些相似但不完全重复的项目
            remaining_items = []
            for item in items:
                if item not in unique_items:
                    # 降低相似度阈值进行二次筛选
                    temp_threshold = self.similarity_threshold
                    self.similarity_threshold = 0.95  # 只排除几乎完全相同的
                    
                    if not self.is_duplicate(item, data_type):
                        remaining_items.append(item)
                        self.add_item(item, data_type)
                    
                    self.similarity_threshold = temp_threshold
                    
                    if len(unique_items) + len(remaining_items) >= min_count:
                        break
            
            unique_items.extend(remaining_items)
        
        return unique_items[:min_count]