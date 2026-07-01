#!/usr/bin/env python3
"""
Ollama模型安装和配置脚本
用于一键安装和配置Ollama本地模型
"""

import os
import subprocess
import sys
import time

def check_ollama_installed():
    """检查Ollama是否已安装"""
    try:
        result = subprocess.run(['ollama', '--version'], 
                              capture_output=True, text=True, shell=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False

def install_ollama():
    """安装Ollama"""
    print("正在安装Ollama...")
    
    if sys.platform == 'win32':
        # Windows安装
        print("请手动下载并安装Ollama for Windows:")
        print("1. 访问: https://ollama.com/download/windows")
        print("2. 下载并运行安装程序")
        print("3. 安装完成后重新运行此脚本")
        return False
    elif sys.platform == 'darwin':
        # macOS安装
        print("请手动下载并安装Ollama for macOS:")
        print("1. 访问: https://ollama.com/download/mac")
        print("2. 下载并运行安装程序")
        print("3. 安装完成后重新运行此脚本")
        return False
    else:
        # Linux安装
        try:
            subprocess.run(['curl', '-fsSL', 'https://ollama.com/install.sh'], 
                          check=True, shell=False)
            print("使用curl安装Ollama...")
            subprocess.run(['sh', '-c', '$(curl -fsSL https://ollama.com/install.sh)'], 
                          check=True, shell=True)
            return True
        except Exception as e:
            print(f"安装失败: {e}")
            return False

def pull_models():
    """拉取Ollama模型"""
    models = [
        "llama3.2",  # 对话模型
        "nomic-embed-text",  # 向量模型
        "qwen2.5:7b",  # 可选: 通义千问模型
        "mistral",  # 可选: Mistral模型
    ]
    
    print("正在拉取Ollama模型...")
    for model in models:
        print(f"拉取模型: {model}")
        try:
            subprocess.run(['ollama', 'pull', model], 
                          check=True, shell=False)
            print(f"[成功] 成功拉取: {model}")
        except Exception as e:
            print(f"[失败] 拉取失败 {model}: {e}")

def start_ollama_service():
    """启动Ollama服务"""
    print("启动Ollama服务...")
    
    if sys.platform == 'win32':
        # Windows
        try:
            subprocess.run(['ollama', 'serve'], 
                          start_new_session=True, shell=True)
            print("Ollama服务已启动")
            return True
        except Exception as e:
            print(f"启动失败: {e}")
            return False
    else:
        # Linux/macOS
        try:
            subprocess.Popen(['ollama', 'serve'], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE)
            print("Ollama服务已启动")
            return True
        except Exception as e:
            print(f"启动失败: {e}")
            return False

def test_ollama_connection():
    """测试Ollama连接"""
    print("测试Ollama连接...")
    time.sleep(3)  # 等待服务启动
    
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags')
        if response.status_code == 200:
            print("[正常] Ollama连接成功")
            models = response.json().get('models', [])
            if models:
                print("已安装的模型:")
                for model in models:
                    print(f"  - {model['name']}")
            return True
        else:
            print("❌ Ollama连接失败")
            return False
    except Exception as e:
        print(f"❌ 连接测试失败: {e}")
        return False

def create_ollama_config():
    """创建Ollama配置文件"""
    config_content = """# Ollama配置
# 设置环境变量以使用Ollama模型
# Windows: set USE_MODEL_TYPE=ollama
# Linux/Mac: export USE_MODEL_TYPE=ollama

# 可用的Ollama模型配置
# 对话模型: llama3.2, qwen2.5:7b, mistral, llama2
# 向量模型: nomic-embed-text, mxbai-embed-large, all-minilm

# 默认配置
USE_MODEL_TYPE=ollama
OLLAMA_CHAT_MODEL=llama3.2
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_BASE_URL=http://localhost:11434
"""
    
    with open('ollama_config.env', 'w', encoding='utf-8') as f:
        f.write(config_content)
    print("✅ 已创建ollama_config.env配置文件")

def main():
    """主函数"""
    print("=" * 50)
    print("Ollama安装和配置脚本")
    print("=" * 50)
    
    # 检查Ollama是否已安装
    if not check_ollama_installed():
        print("Ollama未安装")
        if input("是否安装Ollama? (y/n): ").lower() == 'y':
            if not install_ollama():
                print("请手动安装Ollama后重试")
                return
        else:
            print("安装取消")
            return
    else:
        print("✅ Ollama已安装")
    
    # 拉取模型
    if input("是否拉取模型? (y/n): ").lower() == 'y':
        pull_models()
    
    # 启动服务
    if input("是否启动Ollama服务? (y/n): ").lower() == 'y':
        if not start_ollama_service():
            print("请手动启动Ollama服务: ollama serve")
    
    # 测试连接
    if input("是否测试连接? (y/n): ").lower() == 'y':
        test_ollama_connection()
    
    # 创建配置文件
    create_ollama_config()
    
    print("=" * 50)
    print("安装完成!")
    print("使用方法:")
    print("1. 设置环境变量: set USE_MODEL_TYPE=ollama")
    print("2. 启动Ollama服务: ollama serve")
    print("3. 运行RAG系统: python start.py")
    print("=" * 50)

if __name__ == '__main__':
    main()
