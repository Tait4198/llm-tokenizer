# pip3 install transformers tiktoken
# python3 deepseek_tokenizer.py
import transformers
import tiktoken


def encode_deepseek(text: str) -> list[int]:
    """使用 DeepSeek 分词器编码文本"""
    chat_tokenizer_dir = "./"
    tokenizer = transformers.AutoTokenizer.from_pretrained(
        chat_tokenizer_dir, trust_remote_code=True
    )
    return tokenizer.encode(text)


def encode_gpt(text: str, encoding_name: str = "cl100k_base") -> list[int]:
    """使用 GPT 分词器编码文本 (cl100k_base 用于 GPT-4/GPT-3.5-turbo)"""
    encoding = tiktoken.get_encoding(encoding_name)
    return encoding.encode(text)


def main():
    text = "Hello!"
    print(f"输入文本: {text}")
    print(f"DeepSeek 分词结果: {encode_deepseek(text)}")
    print(f"GPT (cl100k_base) 分词结果: {encode_gpt(text)}")


if __name__ == "__main__":
    main()
