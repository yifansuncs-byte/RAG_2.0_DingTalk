#!/usr/bin/env python3
"""
RAG2.0启动脚本
支持Ollama本地模型和API模型的切换
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def check_ollama():
    """检查Ollama服务状态"""
    try:
        import requests
        response = requests.get('http://localhost:11434/api/tags', timeout=5)
        return response.status_code == 200
    except:
        return False

def start_ollama_service():
    """启动Ollama服务"""
    print("正在启动Ollama服务...")
    
    if sys.platform == 'win32':
        # Windows
        try:
            subprocess.Popen(['ollama', 'serve'], 
                           creationflags=subprocess.CREATE_NEW_CONSOLE)
            print("Ollama服务已启动")
            return True
        except Exception as e:
            print(f"启动Ollama失败: {e}")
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
            print(f"启动Ollama失败: {e}")
            return False

def start_dingtalk_callback():
    """启动钉钉回调服务"""
    print("启动钉钉回调服务...")
    dingtalk_path = Path(__file__).parent / 'dingtalk' / 'dingtalk_callback.py'
    
    if dingtalk_path.exists():
        try:
            subprocess.Popen([sys.executable, str(dingtalk_path)], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE)
            print("钉钉回调服务已启动")
            return True
        except Exception as e:
            print(f"启动钉钉回调服务失败: {e}")
            return False
    else:
        print("钉钉回调服务文件不存在")
        return False

def start_streamlit_app():
    """启动Streamlit应用"""
    print("启动Streamlit应用...")
    app_path = Path(__file__).parent / 'app_qa.py'
    
    if app_path.exists():
        try:
            subprocess.Popen(['streamlit', 'run', str(app_path)], 
                           stdout=subprocess.PIPE, 
                           stderr=subprocess.PIPE)
            print("Streamlit应用已启动")
            return True
        except Exception as e:
            print(f"启动Streamlit应用失败: {e}")
            return False
    else:
        print("Streamlit应用文件不存在")
        return False

def show_menu():
    """显示菜单"""
    print("=" * 50)
    print("RAG2.0(钉钉版) - 启动菜单")
    print("=" * 50)
    
    # 检查当前模型配置
    use_ollama = os.getenv('USE_MODEL_TYPE', 'api').lower() == 'ollama'
    current_model = "Ollama本地模型" if use_ollama else "API模型"
    
    print(f"当前模型: {current_model}")
    print()
    print("1. 使用Ollama本地模型启动")
    print("2. 使用API模型启动")
    print("3. 检查Ollama服务状态")
    print("4. 安装Ollama模型")
    print("5. 退出")
    print("=" * 50)
    
    return input("请选择 (1-5): ")

def install_ollama_models():
    """安装Ollama模型"""
    print("安装Ollama模型...")
    
    models = [
        ("llama3.2", "对话模型"),
        ("nomic-embed-text", "向量模型"),
        ("qwen2.5:7b", "通义千问模型"),
    ]
    
    for model, description in models:
        print(f"安装: {description} ({model})")
        try:
            subprocess.run(['ollama', 'pull', model], 
                          check=True, capture_output=True, text=True)
            print(f"[成功] 成功安装: {model}")
        except subprocess.CalledProcessError as e:
            print(f"[失败] 安装失败 {model}: {e.stderr}")
        except FileNotFoundError:
            print("[失败] Ollama未安装，请先安装Ollama")
            return False
    
    return True

def main():
    """主函数"""
    while True:
        choice = show_menu()
        
        if choice == '1':
            # 使用Ollama模型
            os.environ['USE_MODEL_TYPE'] = 'ollama'
            
            # 检查Ollama服务
            if not check_ollama():
                print("Ollama服务未运行")
                if input("是否启动Ollama服务? (y/n): ").lower() == 'y':
                    if not start_ollama_service():
                        print("请手动启动Ollama: ollama serve")
                        continue
                    time.sleep(3)  # 等待服务启动
                else:
                    continue
            
            # 启动其他服务
            print("使用Ollama本地模型启动系统...")
            start_dingtalk_callback()
            start_streamlit_app()
            
            print("系统启动完成!")
            print("访问地址:")
            print("  - Web界面: http://localhost:8501")
            print("  - 钉钉回调: http://localhost:8080")
            print()
            input("按Enter键返回菜单...")
            
        elif choice == '2':
            # 使用API模型
            os.environ['USE_MODEL_TYPE'] = 'api'
            
            # 检查API密钥
            api_key = os.getenv('DOUBAO_API_KEY')
            dashscope_key = os.getenv('DOUBAO_API_KEY')

            if not api_key or api_key == 'DOUBAO_API_KEY':
                print("[警告] 未设置API密钥")
                print("请在环境变量中设置 DOUBAO_API_KEY")

            if not dashscope_key or dashscope_key == 'DOUBAO_API_KEY':
                print("[警告] 未设置API密钥")
                print("请在环境变量中设置 DOUBAO_API_KEY")
            # 启动其他服务
            print("使用API模型启动系统...")
            start_dingtalk_callback()
            start_streamlit_app()
            
            print("系统启动完成!")
            print("访问地址:")
            print("  - Web界面: http://localhost:8501")
            print("  - 钉钉回调: http://localhost:8080")
            print()
            input("按Enter键返回菜单...")
            
        elif choice == '3':
            # 检查Ollama服务状态
            if check_ollama():
                print("[正常] Ollama服务运行正常")
                try:
                    import requests
                    response = requests.get('http://localhost:11434/api/tags')
                    models = response.json().get('models', [])
                    if models:
                        print("已安装的模型:")
                        for model in models:
                            print(f"  - {model['name']}")
                    else:
                        print("未安装任何模型")
                except Exception as e:
                    print(f"获取模型列表失败: {e}")
            else:
                print("[错误] Ollama服务未运行")
            print()
            input("按Enter键继续...")
            
        elif choice == '4':
            # 安装Ollama模型
            if not check_ollama():
                print("请先启动Ollama服务: ollama serve")
                input("按Enter键继续...")
                continue
            
            install_ollama_models()
            input("按Enter键继续...")
            
        elif choice == '5':
            print("退出系统")
            break
            
        else:
            print("无效选择，请重新输入")

if __name__ == '__main__':
    main()
