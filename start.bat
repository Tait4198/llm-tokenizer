@echo off
REM LLM Tokenizer 一键启动脚本
REM 同时启动后端 API 和前端开发服务器

setlocal enabledelayedexpansion

REM 获取脚本所在目录
cd /d "%~dp0"

echo ========================================
echo    LLM Tokenizer 启动中...
echo ========================================

REM 检查依赖
echo 检查后端依赖...
where uv >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到 uv，请先安装: https://docs.astral.sh/uv/getting-started/installation/
    exit /b 1
)

echo 检查前端依赖...
where pnpm >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到 pnpm，请先安装: npm install -g pnpm
    exit /b 1
)

REM 安装前端依赖（如果需要）
if not exist "frontend\node_modules" (
    echo 安装前端依赖...
    cd frontend
    call pnpm install
    cd ..
)

REM 启动后端
echo 启动后端服务 (http://localhost:8000)...
start "LLM Tokenizer Backend" cmd /c "uv run uvicorn api:app --reload --port 8000"

REM 等待后端启动
timeout /t 2 /nobreak >nul

REM 启动前端
echo 启动前端服务 (http://localhost:5173)...
cd frontend
start "LLM Tokenizer Frontend" cmd /c "pnpm dev"
cd ..

REM 等待前端启动
timeout /t 2 /nobreak >nul

echo.
echo ========================================
echo    服务启动成功!
echo ========================================
echo 后端 API:  http://localhost:8000
echo API 文档:  http://localhost:8000/docs
echo 前端界面:  http://localhost:5173
echo.
echo 按 Ctrl+C 停止后端服务
echo 关闭前端窗口或在前端窗口按 Ctrl+C 停止前端服务
echo.

REM 保持脚本运行，等待用户按 Ctrl+C
pause