# 假数据生成工具

一个专门用于图片文本标注数据集扩充的假数据生成工具。根据输入的标注数据类型和内容，自动生成类似但不重复的假数据。

## 功能特点

- 🎯 **智能类型识别**：自动识别公司名、地址、电话等不同数据类型
- 🔄 **批量生成**：支持一次生成大量假数据
- 🚫 **自动去重**：避免生成重复或过于相似的数据
- 📏 **长度控制**：根据原数据长度生成合适长度的假数据
- 🌐 **多语言支持**：支持中文、日文、英文
- ⚡ **API优化**：通过批量调用减少API请求次数

## 安装环境

使用conda创建环境：

```bash
# 创建conda环境
conda env create -f environment.yml

# 激活环境
conda activate fake-data-gen
```

或使用pip安装依赖：

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python fake_data_gen.py generate \
  --input examples/company_example.json \
  --count 10 \
  --api-key your-openai-api-key \
  --output results.json
```

### 命令参数

- `--input, -i`: 输入JSON文件路径或JSON字符串 (必需)
- `--count, -c`: 生成数据数量 (必需)  
- `--api-key`: OpenAI API密钥 (必需)
- `--output, -o`: 输出文件路径 (可选，默认打印到控制台)
- `--base-url`: OpenAI API基础URL (可选，默认官方地址)
- `--format`: 输出格式，json或yaml (可选，默认json)

### 输入数据格式

输入数据应为JSON数组，每个元素包含以下字段：

```json
[
  {
    "type": "companyName",           // 数据类型 (必需)
    "text": "三菱ファイナンス株式会社",  // 示例文本 (可选，用于参考)
    "bbox": [10, 20, 200, 45]       // 边界框坐标 (可选，用于长度估算)
  }
]
```

### 支持的数据类型

- `companyName`: 公司名称
- `address`: 地址信息  
- `personName`: 人名
- `phone`: 电话号码
- `amount`: 金额数字
- `number`: 数字编号
- `email`: 电子邮箱
- `code`: 编码字符串

## 示例命令

### 查看示例数据格式

```bash
python fake_data_gen.py example --example company
python fake_data_gen.py example --example invoice
python fake_data_gen.py example --example mixed
```

### 验证输入文件

```bash
python fake_data_gen.py validate examples/company_example.json
```

### 生成假数据

```bash
# 使用文件输入
python fake_data_gen.py generate \
  --input examples/company_example.json \
  --count 5 \
  --api-key sk-your-key \
  --output results.json

# 使用JSON字符串输入
python fake_data_gen.py generate \
  --input '[{"type":"companyName","text":"株式会社テスト"}]' \
  --count 3 \
  --api-key sk-your-key
```

## 输出示例

```json
[
  {
    "companyName": "株式会社山田商事",
    "address": "東京都渋谷区1-2-3", 
    "phone": "03-9876-5432"
  },
  {
    "companyName": "田中工業有限会社",
    "address": "大阪府大阪市中央区4-5-6",
    "phone": "06-1111-2222"  
  }
]
```

## 配置优化

### API调用优化
- 使用批量生成减少API调用次数
- 实现请求频率限制避免超限
- 支持自定义批次大小和重试次数

### 数据质量控制
- 基于示例数据分析生成约束条件
- 自动检测和保持原数据的语言类型
- 智能长度控制避免超出标注框范围

## 故障排除

### 常见错误

1. **API密钥错误**: 确保使用有效的OpenAI API密钥
2. **输入格式错误**: 使用`validate`命令检查输入文件格式
3. **网络连接问题**: 检查网络连接或使用自定义base-url

### 调试技巧

- 使用小的count值先测试
- 检查API调用日志输出
- 验证输入数据格式的正确性

## 项目结构

```
fake-data-generate/
├── src/
│   ├── core/                 # 核心逻辑
│   │   ├── api_manager.py    # API调用管理
│   │   └── fake_data_agent.py # 主要Agent类
│   ├── generators/           # 数据生成器
│   │   ├── base_generator.py
│   │   ├── llm_generator.py  # LLM生成器
│   │   ├── rule_generator.py # 规则生成器
│   │   └── specific/         # 特定类型生成器
│   ├── utils/               # 工具模块
│   │   ├── text_analyzer.py  # 文本分析
│   │   ├── deduplicator.py   # 去重处理
│   │   └── length_controller.py # 长度控制
│   └── main.py              # 命令行入口
├── examples/                # 示例数据
├── fake_data_gen.py         # 主程序入口
└── requirements.txt         # 依赖列表
```

## 许可证

本项目采用MIT许可证。