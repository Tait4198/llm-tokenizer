#!/bin/bash

# LLM Tokenizer 一键启动脚本
# 同时启动后端 API 和前端开发服务器

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 清理函数
cleanup() {
    echo -e "\n${YELLOW}正在停止服务...${NC}"
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    echo -e "${GREEN}服务已停止${NC}"
    exit 0
}

# 捕获退出信号
trap cleanup SIGINT SIGTERM

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   LLM Tokenizer 启动中...${NC}"
echo -e "${GREEN}========================================${NC}"

# 检查依赖
echo -e "${YELLOW}检查后端依赖...${NC}"
if ! command -v uv &> /dev/null; then
    echo -e "${RED}错误: 未找到 uv，请先安装: curl -LsSf https://astral.sh/uv/install.sh | sh${NC}"
    exit 1
fi

echo -e "${YELLOW}检查前端依赖...${NC}"
if ! command -v pnpm &> /dev/null; then
    echo -e "${RED}错误: 未找到 pnpm，请先安装: npm install -g pnpm${NC}"
    exit 1
fi

# 安装前端依赖（如果需要）
if [ ! -d "frontend/node_modules" ]; then
    echo -e "${YELLOW}安装前端依赖...${NC}"
    cd frontend && pnpm install && cd ..
fi

# 启动后端
echo -e "${GREEN}启动后端服务 (http://localhost:8000)...${NC}"
uv run uvicorn api:app --reload --port 8000 &
BACKEND_PID=$!

# 等待后端启动
sleep 2

# 启动前端
echo -e "${GREEN}启动前端服务 (http://localhost:5173)...${NC}"
cd frontend && pnpm dev &
FRONTEND_PID=$!
cd ..

# 等待前端启动
sleep 2

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}   服务启动成功!${NC}"
echo -e "${GREEN}========================================${NC}"
echo -e "后端 API:  ${GREEN}http://localhost:8000${NC}"
echo -e "API 文档:  ${GREEN}http://localhost:8000/docs${NC}"
echo -e "前端界面:  ${GREEN}http://localhost:5173${NC}"
echo -e "\n按 ${YELLOW}Ctrl+C${NC} 停止所有服务\n"

# 等待子进程
wait