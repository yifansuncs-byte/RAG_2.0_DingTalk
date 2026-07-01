#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG2.0 依赖安装模块
"""
import re
import sys
import io
import subprocess
from pathlib import Path

# 强制标准输出编码为 UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

MIRROR = "https://pypi.tuna.tsinghua.edu.cn/simple"
DIVIDER = "=" * 60


def 解析依赖文件(文件路径: Path):
    """读取 requirements.txt，返回依赖包名列表"""
    包列表 = []
    if not 文件路径.exists():
        return 包列表
    for 行 in 文件路径.read_text(encoding="utf-8").splitlines():
        行 = 行.strip()
        if not 行 or 行.startswith("#"):
            continue
        匹配 = re.match(r"^([a-zA-Z0-9_\-\.]+)", 行)
        if 匹配:
            包列表.append(匹配.group(1))
    return 包列表


def 检查是否已安装(包名: str) -> bool:
    """检查 Python 包是否已安装"""
    try:
        结果 = subprocess.run(
            [sys.executable, "-m", "pip", "show", 包名],
            capture_output=True, timeout=30
        )
        return 结果.returncode == 0
    except Exception:
        return False


def 翻译pip报错(错误信息: str) -> str:
    """将 pip 英文报错翻译为中文原因说明"""
    小写 = 错误信息.lower()
    if "timeout" in 小写 or "timed out" in 小写:
        return "网络超时，请检查网络连接或稍后重试"
    if "conflict" in 小写 or "incompatible" in 小写:
        return "版本冲突，存在不兼容的依赖关系"
    if "no matching distribution" in 小写 or "could not find" in 小写:
        return "包不存在，请检查包名是否正确"
    if "microsoft visual c++" in 小写 or "c compiler" in 小写 or "build" in 小写:
        return "缺少编译组件，建议安装 Visual C++ Build Tools"
    if "permission denied" in 小写 or "access is denied" in 小写:
        return "权限不足，请以管理员身份运行"
    if "connection" in 小写 or "network" in 小写:
        return "网络连接异常，请检查网络设置"
    if "ssl" in 小写 or "certificate" in 小写:
        return "SSL 证书验证失败，可尝试使用镜像源"
    if "no space" in 小写 or "disk" in 小写:
        return "磁盘空间不足，请清理磁盘后重试"
    简短 = 错误信息.strip().split("\n")[-1][:120] if 错误信息.strip() else "未知原因"
    return 简短


def 安装单个包(包名: str, 镜像源: str):
    """安装单个包，返回(状态, 消息)"""
    if 检查是否已安装(包名):
        return ("跳过", f"{包名} 已存在，跳过安装")

    try:
        结果 = subprocess.run(
            [
                sys.executable, "-m", "pip", "install", 包名,
                "-i", 镜像源,
                "--timeout", "90",
                "--retries", "5",  # 重试5次
            ],
            capture_output=True, text=True, timeout=600
        )
        if 结果.returncode == 0:
            return ("成功", f"{包名} 安装完成")
        else:
            错误原文 = 结果.stderr or ""
            原因 = 翻译pip报错(错误原文)
            return ("失败", f"{包名} 安装失败，失败原因：{原因}")
    except subprocess.TimeoutExpired:
        return ("失败", f"{包名} 安装失败，失败原因：安装超时（超过5分钟）")
    except Exception as e:
        return ("失败", f"{包名} 安装失败，失败原因：{type(e).__name__}")


def 安装全部依赖(项目根目录, 打印标题=True):
    """
    统一依赖安装入口

    参数:
        项目根目录: 项目根目录路径
        打印标题: 是否打印标题横幅

    返回:
        失败数量，0 表示全部成功
    """
    项目根目录 = Path(项目根目录)
    依赖文件路径 = 项目根目录 / "requirements.txt"

    if 打印标题:
        print()
        print(DIVIDER)
        print("  RAG2.0(钉钉版本) 依赖安装")
        print(DIVIDER)

    if not 依赖文件路径.exists():
        print("[提示] 未找到 requirements.txt 文件，跳过依赖安装")
        return 0

    包列表 = 解析依赖文件(依赖文件路径)
    总数 = len(包列表)

    if 总数 == 0:
        print("[提示] requirements.txt 中未检测到依赖包，跳过安装")
        return 0

    print(f"共检测到 {总数} 个待校验依赖包")
    print(f"安装镜像源：{MIRROR}")
    print()

    成功数 = 0
    跳过数 = 0
    失败列表 = []

    for 序号, 包名 in enumerate(包列表, start=1):
        剩余 = 总数 - 序号
        print(f"[{序号}/{总数}] 正在处理依赖：{包名}（剩余 {剩余} 个依赖待安装）")

        状态, 消息 = 安装单个包(包名, MIRROR)

        if 状态 == "跳过":
            print(f"  -> {消息}")
            跳过数 += 1
        elif 状态 == "成功":
            print(f"  -> {消息}")
            成功数 += 1
        else:
            print(f"  -> {消息}")
            失败列表.append(消息)

    print()
    print(DIVIDER)
    print("依赖安装汇总：")
    print(f"  成功安装：{成功数} 个")
    print(f"  已跳过：{跳过数} 个")
    print(f"  安装失败：{len(失败列表)} 个")

    if 失败列表:
        print()
        print("失败清单：")
        for 项 in 失败列表:
            print(f"  x {项}")

    print(DIVIDER)
    return len(失败列表)


if __name__ == "__main__":
    # 【唯一修改：向上一级找到项目根目录】
    项目路径 = Path(__file__).resolve().parent.parent
    try:
        安装全部依赖(项目路径, 打印标题=True)
    except KeyboardInterrupt:
        print("\n[提示] 用户中断安装，已退出")
    except Exception as e:
        print(f"\n[错误] 安装流程异常：{type(e).__name__} - {e}")
        print("[提示] 请检查 Python 环境后重试")