# Fake Data Generation Tool

A specialized fake data generation tool for expanding image text annotation datasets. Automatically generates similar but non-duplicate fake data based on input annotation data types and content.

## Features

- 🎯 **Smart Type Recognition**: Automatically identifies different data types like company names, addresses, phone numbers, etc.
- 🔄 **Batch Generation**: Supports generating large amounts of fake data at once
- 🚫 **Auto Deduplication**: Avoids generating duplicate or overly similar data
- 📏 **Length Control**: Generates fake data of appropriate length based on original data length
- 🌐 **Multi-language Support**: Supports Chinese, Japanese, and English
- ⚡ **API Optimization**: Reduces API request count through batch calls

## Environment Setup

Create environment using conda:

```bash
# Create conda environment
conda env create -f environment.yml

# Activate environment
conda activate fake-data-gen
```

Or install dependencies using pip:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python fake_data_gen.py generate \
  --input examples/company_example.json \
  --count 10 \
  --api-key your-openai-api-key \
  --output results.json
```

### Command Parameters

- `--input, -i`: Input JSON file path or JSON string (required)
- `--count, -c`: Number of data items to generate (required)  
- `--api-key`: OpenAI API key (required)
- `--output, -o`: Output file path (optional, defaults to console output)
- `--base-url`: OpenAI API base URL (optional, defaults to official address)
- `--format`: Output format, json or yaml (optional, defaults to json)

### Input Data Format

Input data should be a JSON array with each element containing the following fields:

```json
[
  {
    "type": "companyName",           // Data type (required)
    "text": "三菱ファイナンス株式会社",  // Example text (optional, for reference)
    "bbox": [10, 20, 200, 45]       // Bounding box coordinates (optional, for length estimation)
  }
]
```

### Supported Data Types

- `companyName`: Company names
- `address`: Address information  
- `personName`: Person names
- `phone`: Phone numbers
- `amount`: Amount numbers
- `number`: Number codes
- `email`: Email addresses
- `code`: Code strings

## Example Commands

### View Example Data Formats

```bash
python fake_data_gen.py example --example company
python fake_data_gen.py example --example invoice
python fake_data_gen.py example --example mixed
```

### Validate Input File

```bash
python fake_data_gen.py validate examples/company_example.json
```

### Generate Fake Data

```bash
# Using file input
python fake_data_gen.py generate \
  --input examples/company_example.json \
  --count 5 \
  --api-key sk-your-key \
  --output results.json

# Using JSON string input
python fake_data_gen.py generate \
  --input '[{"type":"companyName","text":"株式会社テスト"}]' \
  --count 3 \
  --api-key sk-your-key
```

## Output Example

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

## Configuration Optimization

### API Call Optimization
- Use batch generation to reduce API call count
- Implement request rate limiting to avoid exceeding limits
- Support custom batch size and retry count

### Data Quality Control
- Generate constraint conditions based on example data analysis
- Automatically detect and maintain original data language type
- Smart length control to avoid exceeding annotation box range

## Troubleshooting

### Common Errors

1. **API Key Error**: Ensure you're using a valid OpenAI API key
2. **Input Format Error**: Use `validate` command to check input file format
3. **Network Connection Issues**: Check network connection or use custom base-url

### Debugging Tips

- Use small count values for initial testing
- Check API call log output
- Verify input data format correctness

## Project Structure

```
fake-data-generate/
├── src/
│   ├── core/                 # Core logic
│   │   ├── api_manager.py    # API call management
│   │   └── fake_data_agent.py # Main Agent class
│   ├── generators/           # Data generators
│   │   ├── base_generator.py
│   │   ├── llm_generator.py  # LLM generator
│   │   ├── rule_generator.py # Rule generator
│   │   └── specific/         # Specific type generators
│   ├── utils/               # Utility modules
│   │   ├── text_analyzer.py  # Text analysis
│   │   ├── deduplicator.py   # Deduplication processing
│   │   └── length_controller.py # Length control
│   └── main.py              # Command line entry
├── examples/                # Example data
├── fake_data_gen.py         # Main program entry
└── requirements.txt         # Dependency list
```

## License

This project is licensed under the MIT License.