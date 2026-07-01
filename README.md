# RAG2.0 人事档案知识库系统

基于 LangChain + ChromaDB 构建的智能人事档案查询系统，支持钉钉机器人问答。

## 功能特性

- 📚 知识库向量化存储（ChromaDB）
- 🔍 智能语义检索（支持 Ollama 本地模型 / 豆包云端 API）
- 🤖 多轮对话记忆
- 📱 钉钉群机器人集成
- 📄 批量文档上传
- 📊 全员统计查询

## 快速开始

### 1. 环境要求

- Python 3.8+
- pip 包管理器

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置系统

#### 3.1 创建配置文件

```bash
cp .env.example .env
```

#### 3.2 配置钉钉机器人（必需）

在钉钉群中创建自定义机器人：

1. 打开钉钉群 → 群设置 → 智能群助手 → 添加机器人
2. 选择"自定义"机器人
3. 勾选"加签"安全设置
4. 记录以下信息：
   - Webhook 地址（包含 `access_token`）
   - 加签密钥（`SEC` 开头的字符串）

将获取的信息填入 `.env` 文件：

```env
DING_WEBHOOK_URL=https://oapi.dingtalk.com/robot/send?access_token=你的token
DING_SIGN_SECRET=SEC你的密钥
```

#### 3.3A 配置豆包 API 模式（二选一）

如果选择使用豆包云端大模型：

1. 访问 [火山引擎控制台](https://console.volcengine.com/ark)
2. 创建 API Key
3. 填入 `.env` 文件：

```env
DOUBAO_API_KEY=你的豆包API密钥
```

#### 3.3B 配置 Ollama 本地模式（二选一）

如果选择使用本地开源模型：

1. 下载并安装 [Ollama](https://ollama.com/)
2. 拉取所需模型：

```bash
# 对话模型
ollama pull qwen2.5-coder:3b

# 向量模型
ollama pull bge-m3:latest
```

3. 启动 Ollama 服务：

```bash
ollama serve
```

### 4. 启动系统

#### 方式一：交互式启动

```bash
python run.py
```

按提示选择运行模式：
- 输入 `1`: 使用豆包 API 模式
- 输入 `2`: 使用本地 Ollama 模式
- 输入 `q`: 退出程序

#### 方式二：直接启动

```bash
# 豆包 API 模式
python run.py 1

# Ollama 本地模式
python run.py 2
```

启动成功后，访问 Web 界面：http://127.0.0.1:8501

## 使用指南

### Web 界面

1. **上传档案**
   - 在左侧边栏点击"上传人事TXT档案"
   - 选择本地 TXT 文件
   - 点击"确认批量上传"

2. **提问查询**
   - 在底部输入框输入问题
   - 系统会自动检索并流式返回答案
   - 支持多轮对话追问

3. **查看文档**
   - 左侧边栏显示已向量化文档列表
   - 点击展开查看文档详情

4. **推送钉钉**
   - 获取答案后，点击"将本次问答发送至钉钉群"按钮
   - 会将问答内容推送到配置的钉钉群

### 钉钉机器人

1. 在钉钉群中 @机器人
2. 输入问题，机器人会自动回复检索结果
3. 支持单次查询和多轮对话

### 查询示例

```
查询张三的入职时间
列出市场部的所有员工
一共有多少员工？
李四的联系电话是什么
```

## 项目结构

```
RAG2.0(钉钉版本)/
├── rag_engine/              # 核心引擎模块
│   ├── config_data.py       # 配置管理
│   ├── rag.py              # RAG 检索链
│   ├── knowledge_base.py    # 知识库管理
│   ├── vector_stores.py     # 向量存储
│   ├── file_history.py      # 对话历史管理
│   ├── split_util.py        # 文本分割工具
│   ├── safe_log.py          # 日志工具
│   └── app_qa.py           # Web 问答界面
├── assets/
│   ├── dingtalk/            # 钉钉集成模块
│   │   ├── dingtalk_server.py     # Webhook 服务
│   │   ├── dingtalk_callback.py   # 回调服务
│   │   └── dingtalk_utils.py      # 工具函数
│   └── scripts/            # 辅助脚本
├── data/                   # 数据文件目录（运行时生成）
├── runtime/                # 运行时数据（向量库、对话历史）
├── docs/                   # 文档
├── run.py                 # 主启动脚本
├── requirements.txt       # 依赖列表
├── .env.example          # 配置文件模板
├── .env                  # 你的本地配置（不提交到 Git）
└── .gitignore            # Git 忽略规则
```

## 技术架构



### 核心组件

| 组件 | 技术栈 | 说明 |
|------|--------|------|
| 向量存储 | ChromaDB | 本地向量数据库 |
| LLM | 豆包 API / Ollama | 云端或本地大模型语言模型 |
| 向量化 | DashScope / Ollama | 文本嵌入模型 |
| Web 框架 | Streamlit | 可视化界面 |
| API 框架 | FastAPI / Flask | 钉钉回调服务 |
| RAG 框架 | LangChain | 检索增强生成框架 |

### 工作流程

```
用户提问
    ↓
向量检索（ChromaDB）
    ↓
构建 Prompt（上下文 + 问题）
    ↓
调用 LLM 生成答案
    ↓
返回结果（支持流式输出）
```

## 常见问题

### 启动相关

**Q: 提示 "未配置钉钉机器人信息"？**
```
A: 检查 .env 文件中的以下配置是否已填写：
   - DING_WEBHOOK_URL
   - DING_SIGN_SECRET
```

**Q: 提示 "未读取到系统环境变量【DOUBAO_API_KEY】"？**
```
A: API 模式需要配置 DOUBAO_API_KEY
   或切换到 Ollama 本地模式
```

**Q: Ollama 模式启动失败？**
```
A: 确保已完成以下操作：
   1. 已安装 Ollama
   2. 已启动服务：ollama serve
   3. 已拉取模型：ollama pull qwen2.5-coder:3b
```

### 查询相关

**Q: 查询结果不准确？**
```
A: 可能的原因：
   1. 知识库数据不足
   2. 文档格式不规范
   3. 问题表述不够清晰
   4. 尝试重新上传文档
```

**Q: 流式输出卡顿？**
```
A: 检查网络连接（API 模式）
   或本地资源占用（Ollama 模式）
```

### 钉钉相关

**Q: 机器人不回复？**
```
A: 检查以下内容：
   1. 是否 @ 了机器人
   2. Webhook 地址是否正确
   3. 签名密钥是否匹配
   4. 查看服务端日志
```

## 安全建议

⚠️ **重要安全提示**

1. **保护配置文件**
   - `.env` 文件包含敏感信息，切勿提交到版本控制系统
   - 已配置在 `.gitignore` 中，请勿修改

2. **定期更新密钥**
   - 定期更换钉钉机器人密钥
   - 定期轮换 API Key

3. **生产环境部署**
   - 使用环境变量管理密钥
   - 考虑使用密钥管理服务
   - 配置访问白名单

4. **密钥泄露处理**
   - 立即在管理后台撤销旧密钥
   - 生成新密钥并更新配置
   - 检查访问日志确认异常访问

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
