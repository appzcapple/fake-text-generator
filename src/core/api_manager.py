import time
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import requests


@dataclass
class APICall:
    prompt: str
    max_tokens: int = 150
    temperature: float = 0.7


class RateLimiter:
    def __init__(self, calls_per_minute: int = 50):
        self.calls_per_minute = calls_per_minute
        self.calls = []
    
    def acquire(self):
        now = time.time()
        self.calls = [call_time for call_time in self.calls if now - call_time < 60]
        
        if len(self.calls) >= self.calls_per_minute:
            sleep_time = 60 - (now - self.calls[0])
            if sleep_time > 0:
                time.sleep(sleep_time)
        
        self.calls.append(now)


class APIManager:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, 
                 calls_per_minute: int = 50):
        self.api_key = api_key
        self.base_url = base_url or "https://api.openai.com/v1"
        self.rate_limiter = RateLimiter(calls_per_minute)
        self.call_cache = {}
        
        # 设置请求头
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def single_call(self, prompt: str, max_tokens: int = 150, 
                   temperature: float = 0.7) -> str:
        cache_key = f"{prompt}_{max_tokens}_{temperature}"
        if cache_key in self.call_cache:
            return self.call_cache[cache_key]
        
        self.rate_limiter.acquire()
        
        # 构建请求数据
        data = {
            "model": "gpt-3.5-turbo",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result_data = response.json()
                result = result_data['choices'][0]['message']['content'].strip()
                self.call_cache[cache_key] = result
                return result
            else:
                print(f"API call failed with status {response.status_code}: {response.text}")
                return ""
                
        except requests.exceptions.RequestException as e:
            print(f"API call failed: {e}")
            time.sleep(2)
            return ""
        except (KeyError, IndexError, json.JSONDecodeError) as e:
            print(f"Failed to parse API response: {e}")
            return ""
    
    def batch_calls(self, api_calls: List[APICall]) -> List[str]:
        results = []
        for call in api_calls:
            result = self.single_call(
                call.prompt, 
                call.max_tokens, 
                call.temperature
            )
            results.append(result)
        
        return results
    
    def generate_batch_with_retry(self, prompt: str, count: int, 
                                max_tokens: int = 150, 
                                temperature: float = 0.7,
                                batch_size: int = 10,
                                max_retries: int = 3) -> List[str]:
        all_results = []
        
        for i in range(0, count, batch_size):
            current_batch_size = min(batch_size, count - i)
            batch_prompt = f"{prompt}\n请生成{current_batch_size}个，每个一行："
            
            # 重试机制
            for retry in range(max_retries):
                try:
                    result = self.single_call(
                        batch_prompt,
                        max_tokens,
                        temperature
                    )
                    
                    if result:
                        items = [item.strip() for item in result.split('\n') if item.strip()]
                        all_results.extend(items[:current_batch_size])
                        break
                    else:
                        if retry < max_retries - 1:
                            print(f"Retry {retry + 1} for batch starting at {i}")
                            time.sleep(1)
                        
                except Exception as e:
                    print(f"Error in batch generation (retry {retry + 1}): {e}")
                    if retry < max_retries - 1:
                        time.sleep(2)
            
            # 如果这一批次没有足够的结果，填充空字符串
            if len(all_results) < i + current_batch_size:
                missing = i + current_batch_size - len(all_results)
                for _ in range(missing):
                    all_results.append("")
        
        return all_results[:count]
    
    def close(self):
        # requests不需要特殊关闭操作
        pass