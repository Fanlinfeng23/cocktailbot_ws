#!/usr/bin/env bash
set -e

# 修改为你的 Isaac Sim 路径
ISAAC_DIR="${HOME}/.local/share/ov/pkg/isaac_sim-2023.1.1"

# 1) 启动外部服务（语音/感知/NLU）
echo "[1/3] 启动语音与感知服务..."
conda run -n isaac_demo python services/server.py > services.log 2>&1 &

# 2) 启动 Isaac Sim（带流式渲染可选）
echo "[2/3] 启动 Isaac Sim..."
${ISAAC_DIR}/kit/python.sh -m pip install matplotlib  # 仅为保存截图
${ISAAC_DIR}/python.sh isaac_app/main_orchestrator.py
