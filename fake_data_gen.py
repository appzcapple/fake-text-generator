#!/usr/bin/env python3
"""
假数据生成工具入口点
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.main import cli

if __name__ == '__main__':
    cli()