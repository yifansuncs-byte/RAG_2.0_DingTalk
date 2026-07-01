# Git 仓库清理说明

由于之前的 Git 历史中包含敏感信息，需要手动清理并重新初始化仓库。

## 清理步骤

### 1. 在 Windows 文件资源管理器中手动删除 `.git` 文件夹

进入项目目录，找到并删除 `.git` 文件夹：
```
C:\Users\12956\OneDrive\Desktop\新建文件夹\RAG2.0(钉钉版本)\.git
```

### 2. 重新初始化 Git 仓库

在项目目录打开终端，执行：

```bash
cd "C:\Users\12956\OneDrive\Desktop\新建文件夹\RAG2.0(钉钉版本)"
git init
```

### 3. 添加文件并提交

```bash
git add .
git commit -m "Initial commit: RAG2.0 钉钉版人事档案知识库系统"
```

### 4. 连接到 GitHub 仓库

由于原仓库已经存在敏感信息，建议：

**选项 A：在 GitHub 上创建新仓库**
1. 删除旧仓库：https://github.com/yifansuncs-byte/RAG2.0-dingtalk
2. 创建同名的新仓库（或使用新名称）
3. 连接新仓库：
```bash
git remote add origin https://github.com/your-username/RAG2.0-dingtalk.git
git branch -M main
git push -u origin main
```

**选项 B：强制推送到原仓库（已清理历史）**
```bash
git remote add origin https://github.com/yifansuncs-byte/RAG2.0-dingtalk.git
git branch -M main
git push -f origin main
```
⚠️ 注意：强制推送会覆盖远程仓库历史

### 5. 撤销钉钉机器人 Token

**重要！** 之前的钉钉机器人 Token 已泄露，需要：

1. 进入钉钉群 → 群设置 → 智能群助手
2. 找到相关机器人，点击设置
3. 删除该机器人或停用
4. 创建新的机器人，获取新的 Token 和密钥
5. 将新配置填入 `.env` 文件

## 验证清理结果

提交后，检查 Git 历史是否还包含敏感信息：

```bash
git log show --all --format=fuller
```

确认代码文件中不再包含：
- 硬编码的 `access_token`
- 硬编码的 `DING_SIGN_SECRET`

## 完成后的文件状态

- ✅ `.env` 文件：包含你的本地配置，不会被 Git 跟踪
- ✅ `.env.example` 文件：配置模板，可安全提交
- ✅ `.gitignore`：已正确配置，忽略敏感文件
- ✅ 代码文件：所有配置改为从环境变量读取
- ✅ README.md：包含完整的使用说明

## 安全提醒

1. 在 GitHub 上检查仓库设置，启用分支保护
2. 定期检查代码中是否有硬编码的配置
3. 使用 `.env` 文件管理所有敏感配置
4. 永远不要提交 `.env` 文件到版本控制
