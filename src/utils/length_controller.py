import re
from typing import List, Tuple


class LengthController:
    def __init__(self):
        pass
    
    def calculate_display_width(self, text: str) -> int:
        width = 0
        for char in text:
            if re.match(r'[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]', char):
                # 中日文字符显示宽度为2
                width += 2
            else:
                # 英文、数字、符号显示宽度为1
                width += 1
        return width
    
    def truncate_by_length(self, text: str, max_length: int) -> str:
        if len(text) <= max_length:
            return text
        
        # 简单截断
        return text[:max_length]
    
    def truncate_by_display_width(self, text: str, max_width: int) -> str:
        if self.calculate_display_width(text) <= max_width:
            return text
        
        result = ""
        current_width = 0
        
        for char in text:
            char_width = 2 if re.match(r'[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]', char) else 1
            
            if current_width + char_width > max_width:
                break
            
            result += char
            current_width += char_width
        
        return result
    
    def pad_to_length(self, text: str, target_length: int, pad_char: str = ' ') -> str:
        if len(text) >= target_length:
            return text
        
        padding_needed = target_length - len(text)
        return text + pad_char * padding_needed
    
    def adjust_text_length(self, text: str, min_length: int, max_length: int) -> str:
        current_length = len(text)
        
        if current_length > max_length:
            # 需要截断
            return self.truncate_by_length(text, max_length)
        elif current_length < min_length:
            # 需要填充
            return self.pad_to_length(text, min_length)
        else:
            return text
    
    def batch_adjust_length(self, texts: List[str], min_length: int, 
                          max_length: int) -> List[str]:
        return [self.adjust_text_length(text, min_length, max_length) 
                for text in texts]
    
    def estimate_bbox_fit(self, text: str, bbox: Tuple[int, int, int, int]) -> bool:
        x1, y1, x2, y2 = bbox
        bbox_width = x2 - x1
        bbox_height = y2 - y1
        
        # 简单估算：假设平均字符宽度
        display_width = self.calculate_display_width(text)
        estimated_pixel_width = display_width * 8  # 假设每个字符宽度为8像素
        
        return estimated_pixel_width <= bbox_width
    
    def adjust_for_bbox(self, text: str, bbox: Tuple[int, int, int, int]) -> str:
        if self.estimate_bbox_fit(text, bbox):
            return text
        
        # 如果不适合，逐步截断直到适合
        for i in range(len(text), 0, -1):
            truncated = text[:i]
            if self.estimate_bbox_fit(truncated, bbox):
                return truncated
        
        return text[:1] if text else ""
    
    def suggest_length_range(self, examples: List[str], 
                           bbox_constraints: List[Tuple[int, int, int, int]] = None) -> Tuple[int, int]:
        if not examples:
            return 1, 20
        
        lengths = [len(text) for text in examples]
        min_len = min(lengths)
        max_len = max(lengths)
        
        # 考虑一些变化空间
        suggested_min = max(1, min_len - 2)
        suggested_max = min(100, max_len + 3)
        
        # 如果有bbox约束，进一步调整
        if bbox_constraints:
            max_bbox_width = max(x2 - x1 for x1, y1, x2, y2 in bbox_constraints)
            # 估算最大字符数
            estimated_max_chars = max_bbox_width // 8
            suggested_max = min(suggested_max, estimated_max_chars)
        
        return suggested_min, suggested_max
    
    def analyze_length_distribution(self, texts: List[str]) -> dict:
        if not texts:
            return {}
        
        lengths = [len(text) for text in texts]
        display_widths = [self.calculate_display_width(text) for text in texts]
        
        return {
            'char_count': {
                'min': min(lengths),
                'max': max(lengths),
                'avg': sum(lengths) / len(lengths),
                'median': sorted(lengths)[len(lengths) // 2]
            },
            'display_width': {
                'min': min(display_widths),
                'max': max(display_widths),
                'avg': sum(display_widths) / len(display_widths),
                'median': sorted(display_widths)[len(display_widths) // 2]
            }
        }