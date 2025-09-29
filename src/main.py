import json
import os
import sys
from pathlib import Path

import click
import yaml

from .core.fake_data_agent import FakeDataAgent


def load_config(config_path: str = None) -> dict:
    """加载配置文件"""
    if config_path and os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            if config_path.endswith('.yaml') or config_path.endswith('.yml'):
                return yaml.safe_load(f)
            else:
                return json.load(f)
    
    # 默认配置
    return {
        'api_key': os.getenv('OPENAI_API_KEY'),
        'base_url': os.getenv('OPENAI_BASE_URL'),
        'calls_per_minute': 50
    }


def validate_input_data(data: list) -> bool:
    """验证输入数据格式"""
    if not isinstance(data, list):
        return False
    
    for item in data:
        if not isinstance(item, dict):
            return False
        if 'type' not in item:
            return False
        # text和bbox是可选的
    
    return True


@click.group()
def cli():
    """假数据生成工具 - 用于扩充图片标注数据集"""
    pass


@cli.command()
@click.option('--input', '-i', 
              help='输入JSON文件路径或JSON字符串',
              required=True)
@click.option('--count', '-c', 
              type=int, 
              help='生成数据数量',
              required=True)
@click.option('--output', '-o', 
              help='输出文件路径 (可选，默认打印到控制台)')
@click.option('--api-key', 
              help='OpenAI API密钥',
              required=True)
@click.option('--base-url', 
              help='OpenAI API基础URL (可选)',
              default='https://api.openai.com/v1')
@click.option('--format', 'output_format',
              type=click.Choice(['json', 'yaml']),
              default='json',
              help='输出格式')
def generate(input, count, output, api_key, base_url, output_format):
    """生成假数据
    
    输入格式示例:
    [{"type": "companyName", "text": "三菱ファイナンス株式会社", "bbox": [10, 20, 80, 45]}, ...]
    """
    _generate_sync(input, count, output, api_key, base_url, output_format)


def _generate_sync(input_data, count, output, api_key, base_url, output_format):
    try:
        # 解析输入数据
        if os.path.exists(input_data):
            # 从文件读取
            with open(input_data, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            # 直接解析JSON字符串
            data = json.loads(input_data)
        
        # 验证输入数据
        if not validate_input_data(data):
            click.echo("错误：输入数据格式无效", err=True)
            sys.exit(1)
        
        # 创建Agent
        agent = FakeDataAgent(
            api_key=api_key,
            base_url=base_url
        )
        
        try:
            # 生成假数据
            click.echo(f"开始生成 {count} 条假数据...")
            results = agent.generate_fake_data(data, count)
            
            # 输出结果
            if output_format == 'yaml':
                output_content = yaml.dump(results, allow_unicode=True, default_flow_style=False)
            else:
                output_content = json.dumps(results, ensure_ascii=False, indent=2)
            
            if output:
                # 写入文件
                with open(output, 'w', encoding='utf-8') as f:
                    f.write(output_content)
                click.echo(f"结果已保存到: {output}")
            else:
                # 打印到控制台
                click.echo(output_content)
            
            # 显示统计信息
            stats = agent.get_generation_stats()
            click.echo(f"\n生成完成！统计信息:")
            click.echo(f"- 总数据条数: {len(results)}")
            click.echo(f"- API缓存大小: {stats['api_cache_size']}")
            
        finally:
            agent.close()
            
    except json.JSONDecodeError as e:
        click.echo(f"错误：JSON格式无效 - {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"错误：{e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--example', '-e',
              type=click.Choice(['company', 'invoice', 'mixed']),
              default='company',
              help='示例类型')
def example(example):
    """显示输入数据格式示例"""
    
    examples = {
        'company': [
            {"type": "companyName", "text": "三菱ファイナンス株式会社", "bbox": [10, 20, 200, 45]},
            {"type": "address", "text": "東京都中央区1−1−３", "bbox": [10, 60, 180, 85]},
            {"type": "phone", "text": "03-1234-5678", "bbox": [10, 100, 120, 125]}
        ],
        'invoice': [
            {"type": "companyName", "text": "株式会社サンプル", "bbox": [50, 30, 250, 55]},
            {"type": "amount", "text": "¥150,000", "bbox": [300, 200, 400, 225]},
            {"type": "number", "text": "INV-2023-001", "bbox": [50, 250, 180, 275]}
        ],
        'mixed': [
            {"type": "companyName", "text": "トヨタ自動車株式会社", "bbox": [20, 40, 280, 65]},
            {"type": "personName", "text": "田中太郎", "bbox": [20, 80, 120, 105]},
            {"type": "address", "text": "愛知県豊田市トヨタ町1", "bbox": [20, 120, 250, 145]},
            {"type": "email", "text": "tanaka@example.com", "bbox": [20, 160, 200, 185]},
            {"type": "amount", "text": "¥2,500,000", "bbox": [300, 160, 400, 185]}
        ]
    }
    
    click.echo(f"输入数据格式示例 - {example}:")
    click.echo(json.dumps(examples[example], ensure_ascii=False, indent=2))


@cli.command()
def config_template():
    """生成配置文件模板"""
    
    template = {
        'api_key': 'your-openai-api-key-here',
        'base_url': 'https://api.openai.com/v1',  # 可选，使用自定义API端点
        'calls_per_minute': 50,
        'generation_settings': {
            'batch_size': 10,
            'temperature': 0.7,
            'max_retries': 3
        }
    }
    
    click.echo("配置文件模板 (config.yaml):")
    click.echo(yaml.dump(template, default_flow_style=False))


@cli.command()
@click.argument('input_file')
def validate(input_file):
    """验证输入文件格式"""
    
    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if validate_input_data(data):
            click.echo(f"✅ 输入文件格式正确")
            click.echo(f"- 数据项数: {len(data)}")
            
            # 统计类型分布
            types = {}
            for item in data:
                type_name = item['type']
                types[type_name] = types.get(type_name, 0) + 1
            
            click.echo("- 类型分布:")
            for type_name, count in types.items():
                click.echo(f"  {type_name}: {count}")
        else:
            click.echo("❌ 输入文件格式不正确")
            
    except json.JSONDecodeError as e:
        click.echo(f"❌ JSON格式错误: {e}")
    except FileNotFoundError:
        click.echo(f"❌ 文件不存在: {input_file}")
    except Exception as e:
        click.echo(f"❌ 验证失败: {e}")


if __name__ == '__main__':
    cli()