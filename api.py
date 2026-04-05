"""
LLM Tokenizer API - 提供文本分词服务的REST API
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from tokenizers import Tokenizer
import tiktoken

app = FastAPI(
    title="LLM Tokenizer API",
    description="提供文本分词服务的API，支持DeepSeek和GPT分词器",
    version="1.0.0"
)

# 添加CORS支持，便于前端页面调用
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 预加载分词器
deepseek_tokenizer = None
gpt_encodings = {}


def get_deepseek_tokenizer():
    """获取DeepSeek分词器实例（懒加载）"""
    global deepseek_tokenizer
    if deepseek_tokenizer is None:
        deepseek_tokenizer = Tokenizer.from_file("./tokenizer.json")
    return deepseek_tokenizer


def get_gpt_encoding(encoding_name: str = "cl100k_base"):
    """获取GPT分词器实例（懒加载）"""
    if encoding_name not in gpt_encodings:
        gpt_encodings[encoding_name] = tiktoken.get_encoding(encoding_name)
    return gpt_encodings[encoding_name]


def compute_token_positions_transformers(text: str, tokenizer) -> list[dict]:
    """
    使用tokenizers库计算每个token的位置（直接获取精确的offset信息）
    """
    encoding = tokenizer.encode(text)
    result = []

    for token_id, (start, end) in zip(encoding.ids, encoding.offsets):
        token_text = text[start:end]
        result.append({
            "id": token_id,
            "text": token_text,
            "start": start,
            "end": end
        })

    return result


def compute_token_positions_tiktoken(text: str, encoding) -> list[dict]:
    """
    计算tiktoken token的位置（基于字节偏移）
    tiktoken 在字节级别工作，需要正确处理 UTF-8 多字节字符
    """
    tokens = encoding.encode(text, allowed_special="all")
    result = []

    # 使用 decode_tokens_bytes 获取每个token的原始字节
    # 注意：decode([token_id]) 对于不完整UTF-8序列会返回替换字符，导致字节长度错误
    token_bytes_list = encoding.decode_tokens_bytes(tokens)

    # 预计算每个字符的字节边界
    char_byte_boundaries = []
    byte_pos = 0
    for char in text:
        char_bytes = char.encode('utf-8')
        char_byte_boundaries.append((byte_pos, byte_pos + len(char_bytes)))
        byte_pos += len(char_bytes)

    def get_char_positions(byte_start: int, byte_end: int) -> tuple[int, int]:
        """根据字节位置计算字符位置"""
        # 找出字节范围覆盖的字符
        char_start = len(text)  # 初始化为最大值
        char_end = 0

        for i, (cb_start, cb_end) in enumerate(char_byte_boundaries):
            # 如果字符的字节范围与token字节范围有交集
            if cb_end > byte_start and cb_start < byte_end:
                if i < char_start:
                    char_start = i
                if i >= char_end:
                    char_end = i + 1

        return char_start, char_end

    byte_pos = 0
    for token_id, token_bytes in zip(tokens, token_bytes_list):
        byte_length = len(token_bytes)
        byte_start = byte_pos
        byte_end = byte_pos + byte_length

        # 计算字符位置
        char_start, char_end = get_char_positions(byte_start, byte_end)

        # 尝试解码token字节
        # 如果是完整的UTF-8序列，显示解码文本
        # 如果是不完整的多字节序列，记录字节十六进制并标记为字节级token
        try:
            token_text = token_bytes.decode('utf-8')
            is_byte_token = False
            byte_hex = None
        except UnicodeDecodeError:
            # 字节级token：显示对应字符，但记录字节信息用于可视化
            token_text = text[char_start:char_end]
            is_byte_token = True
            byte_hex = token_bytes.hex()

        result.append({
            "id": token_id,
            "text": token_text,
            "start": char_start,
            "end": char_end,
            "is_byte_token": is_byte_token,
            "byte_hex": byte_hex
        })

        byte_pos = byte_end

    return result


# 请求模型
class TokenizeRequest(BaseModel):
    text: str
    tokenizer: str = "deepseek"  # deepseek, cl100k_base, o200k_base等
    show_tokens: bool = False  # 是否返回每个token的字符串表示
    with_positions: bool = False  # 是否返回位置信息（用于可视化高亮）


class DetokenizeRequest(BaseModel):
    tokens: list[int]
    tokenizer: str = "deepseek"


# 响应模型
class TokenInfo(BaseModel):
    """单个token的详细信息，用于可视化"""
    id: int
    text: str
    start: int  # 在原文中的起始位置
    end: int    # 在原文中的结束位置
    is_byte_token: bool = False  # 是否是字节级token（不完整UTF-8序列）
    byte_hex: Optional[str] = None  # 字节十六进制表示（仅字节级token有）


class TokenizeResponse(BaseModel):
    text: str
    tokenizer: str
    token_count: int
    tokens: list[int]
    token_strings: Optional[list[str]] = None
    token_details: Optional[list[TokenInfo]] = None  # 用于可视化高亮


class DetokenizeResponse(BaseModel):
    tokens: list[int]
    tokenizer: str
    text: str


class TokenizerInfo(BaseModel):
    name: str
    description: str
    vocabulary_size: Optional[int] = None


@app.get("/")
def root():
    """API根路径"""
    return {"message": "LLM Tokenizer API", "docs": "/docs"}


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/tokenizers", response_model=list[TokenizerInfo])
def list_tokenizers():
    """列出所有可用的分词器"""
    return [
        TokenizerInfo(
            name="deepseek",
            description="DeepSeek-V3 分词器"
        ),
        TokenizerInfo(
            name="cl100k_base",
            description="GPT-4/GPT-3.5-turbo 分词器",
            vocabulary_size=100277
        ),
        TokenizerInfo(
            name="o200k_base",
            description="GPT-4o 分词器",
            vocabulary_size=200019
        ),
    ]


@app.post("/tokenize", response_model=TokenizeResponse)
def tokenize(request: TokenizeRequest):
    """
    将文本转换为token ID序列

    - **text**: 要分词的文本
    - **tokenizer**: 分词器类型 (deepseek, cl100k_base, o200k_base等)
    - **show_tokens**: 是否返回每个token的字符串表示
    - **with_positions**: 是否返回位置信息（用于可视化高亮）
    """
    try:
        token_details = None

        if request.tokenizer == "deepseek":
            tokenizer = get_deepseek_tokenizer()
            if request.with_positions:
                # 使用offsets获取精确位置
                details = compute_token_positions_transformers(request.text, tokenizer)
                tokens = [d["id"] for d in details]
                token_strings = [d["text"] for d in details]
                token_details = details
            else:
                encoding = tokenizer.encode(request.text)
                tokens = encoding.ids
                token_strings = None
                if request.show_tokens:
                    token_strings = [tokenizer.decode([t]) for t in tokens]
        else:
            encoding = get_gpt_encoding(request.tokenizer)
            if request.with_positions:
                details = compute_token_positions_tiktoken(request.text, encoding)
                tokens = [d["id"] for d in details]
                token_strings = [d["text"] for d in details]
                token_details = details
            else:
                tokens = encoding.encode(request.text)
                token_strings = None
                if request.show_tokens:
                    token_strings = [encoding.decode([t]) for t in tokens]

        return TokenizeResponse(
            text=request.text,
            tokenizer=request.tokenizer,
            token_count=len(tokens),
            tokens=tokens,
            token_strings=token_strings,
            token_details=token_details
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/detokenize", response_model=DetokenizeResponse)
def detokenize(request: DetokenizeRequest):
    """
    将token ID序列转换回文本

    - **tokens**: token ID列表
    - **tokenizer**: 分词器类型
    """
    try:
        if request.tokenizer == "deepseek":
            tokenizer = get_deepseek_tokenizer()
            text = tokenizer.decode(request.tokens)
        else:
            encoding = get_gpt_encoding(request.tokenizer)
            text = encoding.decode(request.tokens)

        return DetokenizeResponse(
            tokens=request.tokens,
            tokenizer=request.tokenizer,
            text=text
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/tokenize/{tokenizer}")
def quick_tokenize(tokenizer: str, text: str):
    """
    快速分词接口（GET请求）

    - **tokenizer**: 分词器类型
    - **text**: 要分词的文本（URL参数）
    """
    try:
        if tokenizer == "deepseek":
            tok = get_deepseek_tokenizer()
            tokens = tok.encode(text).ids
        else:
            encoding = get_gpt_encoding(tokenizer)
            tokens = encoding.encode(text)

        return {
            "text": text,
            "tokenizer": tokenizer,
            "token_count": len(tokens),
            "tokens": tokens
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class VisualizeResponse(BaseModel):
    """可视化响应，包含用于高亮渲染的所有信息"""
    text: str
    tokenizer: str
    token_count: int
    tokens: list[dict]  # [{id, text, start, end}]
    html_template: str  # 预生成的HTML模板，可直接渲染


@app.post("/visualize", response_model=VisualizeResponse)
def visualize(request: TokenizeRequest):
    """
    专门用于可视化的分词接口

    返回每个token的详细信息（ID、文本、位置），以及预生成的HTML模板。
    前端可以直接使用html_template渲染高亮效果，或使用tokens数组自定义渲染。

    HTML模板使用不同颜色的span标签包裹每个token：
    - 颜色基于token ID生成，确保不同token有不同颜色
    - 每个span有data-token-id属性，方便前端交互
    """
    try:
        if request.tokenizer == "deepseek":
            tokenizer = get_deepseek_tokenizer()
            details = compute_token_positions_transformers(request.text, tokenizer)
        else:
            encoding = get_gpt_encoding(request.tokenizer)
            details = compute_token_positions_tiktoken(request.text, encoding)

        # 生成HTML模板，每个token用不同颜色的span包裹
        html_parts = []
        for d in details:
            # 使用token_id生成一个稳定的颜色（HSL色系）
            hue = (d["id"] * 37) % 360  # 使用质数确保颜色分布均匀

            # 判断是否是字节级token（不完整UTF-8序列）
            is_byte_token = d.get("is_byte_token", False)

            if is_byte_token:
                # 字节级token：淡色背景、虚线边框、tooltip显示字节信息
                color = f"hsl({hue}, 30%, 90%)"
                border_color = f"hsl({hue}, 30%, 60%)"
                border_style = "dashed"
                byte_hex = d.get("byte_hex", "")
                tooltip = f"title=\"字节: {byte_hex}\""
            else:
                # 完整字符token：正常高亮
                color = f"hsl({hue}, 70%, 85%)"
                border_color = f"hsl({hue}, 70%, 50%)"
                border_style = "solid"
                tooltip = ""

            # 转义HTML特殊字符
            escaped_text = d["text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

            html_parts.append(
                f'<span style="background-color: {color}; border: 1px {border_style} {border_color}; padding: 1px 2px; margin: 1px; border-radius: 3px;" data-token-id="{d["id"]}" {tooltip}>{escaped_text}</span>'
            )

        html_template = "".join(html_parts)

        return VisualizeResponse(
            text=request.text,
            tokenizer=request.tokenizer,
            token_count=len(details),
            tokens=details,
            html_template=html_template
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
