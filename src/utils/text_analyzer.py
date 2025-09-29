from typing import List, Dict, Any
from langdetect import detect, detect_langs
import re


class TextAnalyzer:
    def __init__(self):
        self.language_cache = {}
    
    def detect_language(self, text: str) -> str:
        if text in self.language_cache:
            return self.language_cache[text]
        
        try:
            # 移除数字和特殊字符，只检测文字部分
            clean_text = re.sub(r'[0-9\-\s\.,\(\)（）]+', '', text)
            
            if len(clean_text) < 3:
                # 文本太短，根据字符特征判断
                if re.search(r'[\u4e00-\u9fff]', text):
                    lang = 'zh-cn'
                elif re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
                    lang = 'ja'
                else:
                    lang = 'en'
            else:
                detected = detect(clean_text)
                # 转换语言代码
                if detected in ['zh', 'zh-cn']:
                    lang = 'zh-cn'
                elif detected == 'ja':
                    lang = 'ja'
                else:
                    lang = 'en'
            
            self.language_cache[text] = lang
            return lang
            
        except:
            # 检测失败时的后备策略
            if re.search(r'[\u4e00-\u9fff]', text):
                return 'zh-cn'
            elif re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
                return 'ja'
            else:
                return 'en'
    
    def analyze_text_batch(self, texts: List[str]) -> Dict[str, Any]:
        if not texts:
            return {
                'language': 'ja',
                'avg_length': 10,
                'min_length': 1,
                'max_length': 50,
                'char_patterns': {}
            }
        
        # 语言检测
        languages = [self.detect_language(text) for text in texts]
        most_common_lang = max(set(languages), key=languages.count)
        
        # 长度分析
        lengths = [len(text) for text in texts]
        
        # 字符模式分析
        patterns = self.analyze_patterns(texts)
        
        return {
            'language': most_common_lang,
            'avg_length': sum(lengths) / len(lengths),
            'min_length': min(lengths),
            'max_length': max(lengths),
            'char_patterns': patterns
        }
    
    def analyze_patterns(self, texts: List[str]) -> Dict[str, float]:
        if not texts:
            return {}
        
        total_chars = sum(len(text) for text in texts)
        if total_chars == 0:
            return {}
        
        patterns = {
            'has_digits': 0,
            'has_letters': 0,
            'has_symbols': 0,
            'has_chinese': 0,
            'has_japanese': 0,
            'has_spaces': 0
        }
        
        for text in texts:
            if re.search(r'\d', text):
                patterns['has_digits'] += 1
            if re.search(r'[a-zA-Z]', text):
                patterns['has_letters'] += 1
            if re.search(r'[^\w\s]', text):
                patterns['has_symbols'] += 1
            if re.search(r'[\u4e00-\u9fff]', text):
                patterns['has_chinese'] += 1
            if re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
                patterns['has_japanese'] += 1
            if ' ' in text:
                patterns['has_spaces'] += 1
        
        # 转换为比例
        total_texts = len(texts)
        for key in patterns:
            patterns[key] = patterns[key] / total_texts
        
        return patterns
    
    def estimate_display_width(self, text: str) -> float:
        width = 0
        for char in text:
            if re.match(r'[\u4e00-\u9fff\u3040-\u309f\u30a0-\u30ff]', char):
                # 中日文字符宽度为2
                width += 2
            else:
                # 英文和数字宽度为1
                width += 1
        return width
    
    def suggest_constraints(self, examples: List[str]) -> Dict[str, Any]:
        analysis = self.analyze_text_batch(examples)
        
        # 基于分析结果建议约束条件
        constraints = {
            'language': analysis['language'],
            'min_length': max(1, int(analysis['min_length'] * 0.8)),
            'max_length': min(100, int(analysis['max_length'] * 1.2)),
            'preserve_patterns': {}
        }
        
        # 如果大部分文本包含数字，建议保持这个模式
        if analysis['char_patterns'].get('has_digits', 0) > 0.5:
            constraints['preserve_patterns']['include_digits'] = True
        
        return constraints