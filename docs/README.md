# RAG2.0（钉钉版）人事档案知识库管理系统

基于 LangChain + ChromaDB 的智能人事档案知识库问答系统，专为企业人事部门设计，支持钉钉 Webhook 集成和本地/云端双模式部署。

## 🚀 项目概述

这是一个功能强大的人事档案管理系统，利用现代人工智能技术实现：
- 智能问答：基于 RAG（检索增强生成）技术，提供准确的人事信息问答
- 档案管理：支持批量上传、自动分割、去重和向量化存储
- 多轮对话：支持流式输出和会话历史管理
- 钉钉集成：实现群机器人自动回复和消息推送
- 双模式部署：本地 Ollama 模型或云端 API 模型自由切换

## ✨ 核心功能

### 1. 知识库管理
- 支持批量上传 TXT 格式人事档案
- 自动编码检测（UTF-8/GBK）和 MD5 去重
- 智能文档分割：按 `===== 员工人事档案 =====` 分隔符自动拆分
- 向量化存储：使用 ChromaDB 作为向量数据库
- 文档管理：查看已上传文档列表和分块信息

### 2. 智能问答
- RAG 检索增强生成：结合文档检索和大模型生成
- 统计查询：支持统计类问题（如"总共有多少员工"）
- 流式输出：实时显示回答过程
- 多轮对话：会话隔离和历史记录持久化
- 安全日志：完整的操作和错误日志记录

### 3. 钉钉集成
- 群机器人自动回复
- 消息推送功能
- 钉钉回调服务
- 安全验证机制

### 4. 部署模式
| 特性 | 云端 API 模式 | 本地 Ollama 模式 |
|------|-------------|----------------|
| 对话模型 | 豆包 seed-2-0-pro | qwen2.5-coder:3b |
| 向量模型 | doubao-embedding | bge-m3:latest |
| 依赖 | 需要 API 密钥 | 需要安装 Ollama |
| 隐私 | 数据出站 | 完全本地 |
| 成本 | 按使用量计费 | 免费 |

## 🛠️ 快速开始

### 环境要求
- Python 3.8+
- Windows/macOS/Linux
- 网络连接（用于下载依赖和模型）

### 1. 项目克隆
```bash
# 克隆项目到本地
git clone <repository-url>
cd RAG2.0(钉钉版本)
```

### 2. 依赖安装
```bash
# 安装 Python 依赖
pip install -r requirements.txt
```

### 3. 一键启动（Windows）
直接双击 `run.py`，或在命令行运行：
```bash
python run.py
```

启动后会显示菜单，选择运行模式：
- **1、云端API模式**：使用豆包大模型，需配置API密钥
- **2、本地Ollama模式**：使用本地开源模型，需提前启动Ollama服务

### 4. 手动启动
```bash
# 设置运行模式
echo ollama > data/run_mode.txt  # 本地模式
# 或
echo api > data/run_mode.txt    # 云端模式

# 启动网页管理端
streamlit run rag_engine/app_qa.py
```

## 🔧 配置说明

### 1. API 密钥配置（云端模式）
在项目根目录创建 `.env` 文件：
```bash
DOUBAO_API_KEY=your_api_key_here
```

### 2. 钉钉机器人配置
在 `rag_engine/app_qa.py` 中修改：
```python
DING_WEBHOOK = "https://oapi.dingtalk.com/robot/send?access_token=your_token"
DING_SIGN_SECRET = "your_secret"
```

### 3. Ollama 环境准备（本地模式）
1. 下载并安装 Ollama：https://ollama.com/download
2. 拉取必要的模型：
   ```bash
   ollama pull qwen2.5-coder:3b
   ollama pull bge-m3:latest
   ```
3. 启动 Ollama 服务：
   ```bash
   ollama serve
   ```

## 📱 使用指南

### 1. 网页管理端
启动后访问 http://127.0.0.1:8501，即可使用以下功能：

#### 文件管理
- 在侧边栏上传 TXT 格式人事档案
- 查看已上传文档列表和分块信息
- 支持批量处理

#### 智能问答
- 在输入框中提问员工相关问题
- 系统会自动检索相关文档并生成回答
- 支持统计类查询和多轮对话

#### 对话管理
- 查看对话历史
- 清空全部对话记录
- 将问答内容发送到钉钉群

### 2. 钉钉集成
1. 在钉钉群中添加自定义机器人
2. 配置机器人的 Webhook 和 Secret
3. 启动钉钉回调服务：
   ```bash
   python assets/dingtalk/dingtalk_callback.py
   ```
4. 即可在群中通过机器人提问

## 📊 技术架构

### 核心组件
- **LangChain**：RAG 框架和大模型集成
- **ChromaDB**：向量数据库
- **Streamlit**：Web 界面
- **Ollama**：本地大模型服务
- **钉钉开放平台**：企业 IM 集成

### 项目结构
```
RAG2.0(钉钉版本)/
├── rag_engine/              # 核心引擎模块
│   ├── app_qa.py           # Streamlit 前端主入口
│   ├── config_data.py      # 全局配置文件
│   ├── knowledge_base.py   # 知识库服务
│   ├── rag.py              # RAG 链路实现
│   ├── vector_stores.py    # 向量存储封装
│   ├── file_history.py     # 聊天历史管理
│   ├── safe_log.py         # 安全日志模块
│   ├── install_deps.py     # 依赖安装
│   └── split_util.py       # 文档分割工具
├── assets/                  # 资源文件
│   ├── dingtalk/           # 钉钉集成模块
│   │   ├── dingtalk_callback.py
│   │   ├── dingtalk_server.py
│   │   └── dingtalk_utils.py
│   └── scripts/            # 辅助脚本
├── data/                   # 数据存储
│   ├── md5.txt            # 文件MD5缓存
│   ├── run_mode.txt       # 运行模式配置
│   └── run_log.txt        # 运行日志
├── runtime/               # 运行时目录（自动创建）
├── docs/                  # 文档
├── .gitignore             # Git 忽略配置
├── requirements.txt       # Python 依赖清单
└── run.py                 # 启动脚本
```

## 🚀 部署说明

### 生产环境部署
1. 配置域名和 SSL 证书
2. 使用反向代理（如 Nginx）
3. 设置环境变量
4. 配置防火墙和安全组
5. 启动钉钉回调服务

### 性能优化
- 调整分块大小和重叠参数
- 优化向量检索相似度阈值
- 配置模型参数（温度、最大长度等）
- 使用 GPU 加速（如可用）

## 🐛 故障排除

### 常见问题

1. **启动失败**
   - 检查 Python 版本是否符合要求
   - 确认依赖是否正确安装
   - 查看 `run_log.txt` 文件获取详细错误信息

2. **Ollama 相关错误**
   - 确认 Ollama 服务是否正常运行
   - 检查模型是否已正确拉取
   - 查看 Ollama 日志

3. **钉钉集成问题**
   - 检查 Webhook 和 Secret 是否正确
   - 确认网络连接是否正常
   - 查看回调服务日志

## 📚 文档资源

- [OLLAMA 使用指南](OLLAMA使用指南.md)
- [API 文档](docs/api.md)
- [部署指南](docs/deployment.md)

## 🔄 更新日志

### v2.0.0
- 重新设计项目架构
- 新增本地 Ollama 模式
- 优化用户界面
- 增加安全日志功能
- 完善文档分割算法
