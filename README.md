# LLM Tokenizer

文本分词工具，提供 DeepSeek 和 GPT 分词器的可视化服务。

## 项目结构

```
llm-tokenizer/
├── api.py              # FastAPI 后端服务
├── main.py             # 服务启动入口
├── deepseek_tokenizer.py  # 分词器示例脚本
├── tokenizer.json      # DeepSeek 分词器配置
├── tokenizer_config.json
├── pyproject.toml      # Python 项目配置
└── frontend/           # React 前端
    ├── src/
    ├── index.html
    └── package.json
```

## 功能特性

- 支持多种分词器：DeepSeek-V3、GPT-4/GPT-3.5-turbo (cl100k_base)、GPT-4o (o200k_base)
- 文本分词与反分词（token ID → 文本）
- Token 可视化高亮显示
- REST API 接口，带完整 API 文档

## 快速开始

### 一键启动（推荐）

**Linux / macOS:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

该脚本会自动：
- 检查并安装依赖（uv、pnpm）
- 启动后端服务（http://localhost:8000）
- 启动前端服务（http://localhost:5173）
- 按 `Ctrl+C` 可停止服务

### 手动启动

#### 后端

```bash
# 安装依赖
uv sync

# 启动服务
uv run uvicorn api:app --reload --port 8000

# 或使用 main.py
uv run main.py
```

访问 API 文档：http://localhost:8000/docs

#### 前端

```bash
cd frontend

# 安装依赖
pnpm install

# 开发模式
pnpm dev

# 构建
pnpm build
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/tokenize` | POST | 文本分词 |
| `/detokenize` | POST | Token ID 转文本 |
| `/visualize` | POST | 分词可视化（含 HTML 模板） |
| `/tokenizers` | GET | 获取可用分词器列表 |
| `/tokenize/{tokenizer}?text=...` | GET | 快速分词 |

## 技术栈

- **后端**: Python 3.12, FastAPI, tokenizers, tiktoken
- **前端**: React 18, Vite


## 预览

![截图](img/0001.png)