#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
import io
from pathlib import Path
# 仅做编码初始化，不提前导入config
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
except Exception:
    pass

项目根目录 = Path(__file__).resolve().parent
os.chdir(项目根目录)
# 把rag_engine加入Python路径，所有模块导入正常
sys.path.insert(0, str(项目根目录 / "rag_engine"))

分割线 = "=" * 60
模式文件 = 项目根目录 / "data" / "run_mode.txt"

def 保存模式(输入值):
    write_val = "api" if 输入值 == "1" else "ollama"
    os.makedirs(模式文件.parent, exist_ok=True)
    模式文件.write_text(write_val, encoding="utf-8")

def 显示菜单():
    print(分割线)
    print("            RAG2.0(钉钉版本) 启动模式选择")
    print(分割线)
    print("1、云端API模式(豆包大模型，需配置API密钥)")
    print("2、本地Ollama模式(本地开源模型，需提前启动Ollama服务)")
    print("输入 q 可直接退出程序")
    print(分割线)
    return input("请输入数字选择 [1/2/q]：").strip()

def 启动网页端():
    # 先选好模式写入文件，再导入配置加载模型
    from safe_log import safe_info
    safe_info("正在启动知识库网页管理端...")
    safe_info("浏览器访问地址：http://127.0.0.1:8501")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["STREAMLIT_THEME_BASE"] = "light"
    env["PYTHONPATH"] = str(项目根目录 / "rag_engine") + os.pathsep + env.get("PYTHONPATH", "")
    import subprocess
    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(项目根目录 / "rag_engine" / "app_qa.py")],
            cwd=项目根目录, env=env
        )
    except FileNotFoundError:
        from safe_log import safe_error
        safe_error("未检测到streamlit，请执行install_deps.py安装依赖")
    except Exception as e:
        from safe_log import safe_error
        safe_error(f"网页端启动失败：{str(e)}")
    safe_info("Streamlit网页进程已退出")

if __name__ == "__main__":
    try:
        # 优先选择并保存模式，后加载所有业务代码
        if len(sys.argv) > 1 and sys.argv[1] in ("1", "2"):
            保存模式(sys.argv[1])
            启动网页端()
        else:
            while True:
                选择 = 显示菜单()
                if 选择.lower() == "q":
                    print("用户主动退出启动程序")
                    break
                if 选择 in ("1", "2"):
                    保存模式(选择)
                    启动网页端()
                    break
                print("输入无效！仅可输入1、2或q退出\n")
    except KeyboardInterrupt:
        print("用户手动中断程序")
    except Exception as e:
        print(f"启动程序异常：{str(e)}")
        input("按回车键关闭窗口...")