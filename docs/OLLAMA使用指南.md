# RAG2.0 本地Ollama模式使用指南

## 📋 前置要求

### 1. 安装 Ollama
```bash
# Windows (PowerShell)
winget install Ollama.Ollama

# 或手动下载
# 访问 https://ollama.com/download
```

### 2. 启动 Ollama 服务
```bash
# 启动 Ollama 服务（默认端口 11434）
ollama serve

# 或指定端口
OLLAMA_HOST=0.0.0.0 OLLAMA_PORT=11434 ollama serve
```

### 3. 下载本地模型
```bash
# 下载通义千问2.5-7B（推荐，中文效果好）
ollama pull qwen2.5:7b

# 或下载其他模型
ollama pull llama3.1:8b
ollama pull mistral:7b
```

## 🚀 启动方式

### 方式一：交互式选择
```bash
python run.py
# 然后输入 2 选择本地Ollama模式
```

### 方式二：直接启动Ollama模式
```bash
python run.py 2
```

## ⚙️ 配置选项

### 环境变量配置（可选）
```bash
# 设置 Ollama 服务地址（默认：http://localhost:11434）
set OLLAMA_BASE_URL=http://localhost:11434

# 设置使用的模型（默认：qwen2.5:7b）
set OLLAMA_MODEL=qwen2.5:7b
```

### 推荐模型列表
| 模型名 | 大小 | 推荐场景 |
|--------|------|----------|
| `qwen2.5:7b` | ~4.7GB | 中文问答（推荐） |
| `qwen2.5:14b` | ~9GB | 中文复杂推理 |
| `llama3.1:8b` | ~4.7GB | 英文/多语言 |
| `mistral:7b` | ~4.1GB | 通用推理 |

## 🔍 验证安装

### 检查 Ollama 服务状态
```bash
# 测试 API 是否正常
curl http://localhost:11434/api/tags

# 或使用 Python
import requests
resp = requests.get("http://localhost:11434/api/tags")
print(resp.json())
```

### 检查模型是否已下载
```bash
ollama list
```

## ⚠️ 常见问题

### Q1: 启动后提示 "Connection refused"
**A:** Ollama 服务未启动，请先运行 `ollama serve`

### Q2: 提示 "Model not found"
**A:** 模型未下载，运行 `ollama pull qwen2.5:7b`

### Q3: 回复速度很慢
**A:** 
- 检查电脑硬件配置（推荐 16GB+ RAM）
- 尝试使用更小的模型（如 qwen2.5:7b）
- 关闭其他占用资源的程序

### Q4: 切换回云端API模式
**A:** 重新运行 `python run.py` 并选择 `1`

## 📝 使用示例

### 1. 启动系统
```bash
# 终端1：启动 Ollama 服务
ollama serve

# 终端2：启动 RAG 系统
python run.py 2
```

### 2. 访问Web界面
浏览器打开：http://127.0.0.1:8501

### 3. 上传人事档案
在侧边栏上传 TXT 文件并点击"确认批量上传"

### 4. 开始问答
在输入框提问，例如：
- "张三的基本信息是什么？"
- "公司一共有多少员工？"
- "列出所有员工名单"

## 🔄 切换模式

系统会自动读取 `run_mode.txt` 文件：
- `api` = 云端豆包API模式
- `ollama` = 本地Ollama模式

手动切换只需重新运行 `python run.py` 并选择对应模式即可。
