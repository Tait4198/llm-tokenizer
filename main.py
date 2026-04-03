"""
LLM Tokenizer - 文本分词工具

启动API服务:
    uv run uvicorn api:app --reload --port 8000

访问API文档:
    http://localhost:8000/docs
"""
import uvicorn


def main():
    """启动API服务器"""
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()