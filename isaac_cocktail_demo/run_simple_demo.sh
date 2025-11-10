#!/usr/bin/env bash
set -e

# ============================================
# Isaac Sim 云端部署配置
# ============================================
# 根据 Isaac Lab 官方文档，云端部署通常使用 conda 环境
# 请根据你的实际安装方式选择以下配置之一：

# 方式1: 使用 Isaac Lab conda 环境（推荐，适用于云端）
USE_CONDA=true
CONDA_ENV_NAME="isaac-sim"  # 根据你的 conda 环境名称修改

# 方式2: 使用本地安装路径（如果使用传统安装方式）
USE_CONDA=false
ISAAC_DIR="${HOME}/.local/share/ov/pkg/isaac-sim-2023.1.1"

# ============================================
# 自动检测 Isaac Sim 路径
# ============================================
if [ "$USE_CONDA" = true ]; then
    # 检查 conda 环境是否存在
    if command -v conda &> /dev/null; then
        if conda env list | grep -q "^${CONDA_ENV_NAME} "; then
            echo "检测到 conda 环境: ${CONDA_ENV_NAME}"
            PYTHON_CMD="conda run -n ${CONDA_ENV_NAME} python"
        else
            echo "警告: 未找到 conda 环境 ${CONDA_ENV_NAME}"
            echo "尝试使用 isaac-sim 命令..."
            if command -v isaac-sim &> /dev/null; then
                PYTHON_CMD="isaac-sim --python"
            else
                echo "错误: 无法找到 Isaac Sim，请检查 conda 环境或安装路径"
                exit 1
            fi
        fi
    else
        echo "错误: 未找到 conda 命令"
        exit 1
    fi
else
    # 使用传统路径方式
    if [ ! -d "$ISAAC_DIR" ]; then
        echo "错误: 未找到 Isaac Sim 目录: $ISAAC_DIR"
        echo "请修改脚本中的 ISAAC_DIR 变量为你的 Isaac Sim 安装路径"
        exit 1
    fi
    PYTHON_CMD="${ISAAC_DIR}/python.sh"
fi

# 切换到脚本所在目录
cd "$(dirname "$0")"

echo "=========================================="
echo "启动简化的鸡尾酒调制演示"
echo "=========================================="
echo "使用 Python 命令: $PYTHON_CMD"
echo ""

# 可选：启动外部服务（如果需要语音识别和NLU）
# 如果只想用文本输入，可以注释掉这部分
START_SERVICES=false
if [ "$START_SERVICES" = true ]; then
    echo "[1/2] 启动语音与NLU服务..."
    if [ -f "services/server.py" ]; then
        if [ "$USE_CONDA" = true ]; then
            conda run -n ${CONDA_ENV_NAME} python services/server.py > services.log 2>&1 &
        else
            python3 services/server.py > services.log 2>&1 &
        fi
        SERVICE_PID=$!
        echo "服务已启动 (PID: $SERVICE_PID)"
        sleep 2  # 等待服务启动
    else
        echo "警告: 未找到 services/server.py，将使用本地简单解析"
    fi
fi

# 启动 Isaac Sim 并运行演示
echo "[2/2] 启动 Isaac Sim 并运行演示..."
echo ""
echo "提示："
echo "  - 可以选择文本输入或语音输入"
echo "  - 输入命令例如：'来一杯长岛冰茶'"
echo "  - 可以选择是否录制视频"
echo ""

$PYTHON_CMD isaac_app/simple_demo.py

# 清理：如果启动了服务，尝试停止
if [ ! -z "$SERVICE_PID" ]; then
    echo ""
    echo "正在停止服务..."
    kill $SERVICE_PID 2>/dev/null || true
fi

echo ""
echo "演示结束"

