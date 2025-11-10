#!/usr/bin/env bash
set -euo pipefail

# ============================================
#  Isaac Lab / Isaac Sim 云端运行启动器（Alicloud）
#  优先使用 Isaac Automator 部署产物中的 isaaclab.sh
#  失败时降级到传统 ISAAC_DIR/python.sh
# ============================================

# [可选] 是否无头运行（仅训练/无可视化时可设为 true）
HEADLESS=${HEADLESS:-false}

# 你的演示脚本（建议用绝对路径避免 cwd 变化影响）
DEMO_SCRIPT_PATH="${DEMO_SCRIPT_PATH:-$(pwd)/isaac_app/simple_demo.py}"

# 是否启动外部语音/NLU服务
START_SERVICES=${START_SERVICES:-false}

# 传统安装的 Isaac Sim 路径（仅在找不到 isaaclab.sh 时使用）
ISAAC_DIR_DEFAULT="${HOME}/.local/share/ov/pkg/isaac-sim-2023.1.1"

# ============================================
#  一、自动发现 isaaclab.sh（Automator 云镜像）
# ============================================
find_isaaclab_sh() {
  # 常见位置（Automator 部署后通常会把项目放到 $HOME 或桌面）
  local candidates=(
    "${HOME}/IsaacLab/isaaclab.sh"
    "${HOME}/isaaclab.sh"
    "${HOME}/Desktop/isaaclab.sh"
    # 若你把 IsaacLab 克隆到别处，可在此追加目录
  )
  for f in "${candidates[@]}"; do
    if [[ -f "$f" && -x "$f" ]]; then
      echo "$f"
      return 0
    fi
  done
  # 最后再全家桶搜一轮（限深度，避免卡太久）
  local found
  found=$(find "${HOME}" -maxdepth 3 -type f -name "isaaclab.sh" 2>/dev/null | head -n 1 || true)
  if [[ -n "${found:-}" ]]; then
    echo "$found"
    return 0
  fi
  return 1
}

# ============================================
#  二、选择运行命令
#     1) 首选 isaaclab.sh -p <script.py>
#     2) 兜底 ISAAC_DIR/python.sh <script.py>
# ============================================
PY_LAUNCH=()
if isaaclab_sh="$(find_isaaclab_sh)"; then
  echo "✅ 检测到 isaaclab.sh: ${isaaclab_sh}"
  PY_LAUNCH=("${isaaclab_sh}" -p)
else
  echo "⚠️  未发现 isaaclab.sh，尝试传统安装路径..."
  ISAAC_DIR="${ISAAC_DIR:-$ISAAC_DIR_DEFAULT}"
  if [[ ! -d "$ISAAC_DIR" ]]; then
    echo "❌ 未找到 Isaac Sim 目录: $ISAAC_DIR"
    echo "请确认你是通过 Isaac Automator 部署（推荐，云端会自带 isaaclab.sh），"
    echo "或把 ISAAC_DIR 设置到正确的本地安装路径（含 python.sh）。"
    exit 1
  fi
  if [[ ! -x "${ISAAC_DIR}/python.sh" ]]; then
    echo "❌ 未找到可执行的 ${ISAAC_DIR}/python.sh"
    exit 1
  fi
  echo "✅ 使用传统路径: ${ISAAC_DIR}/python.sh"
  PY_LAUNCH=("${ISAAC_DIR}/python.sh")
fi

# ============================================
#  三、显示模式（无头/有头）
#  - Automator 的云桌面默认可视化，无需特殊设置
#  - 纯训练或CI环境可设 HEADLESS=true
# ============================================
EXTRA_FLAGS=()
if [[ "$HEADLESS" == "true" ]]; then
  # Isaac Lab/Sim 5.x 在无头渲染时支持 --no-window / --headless 等模式
  # 这里统一传递常见无头标记，若无效也不会报错（脚本会忽略未知flag）
  EXTRA_FLAGS+=(--no-window --headless)
  export DISPLAY=${DISPLAY:-}
  echo "🎛️  无头模式: 启用 ${EXTRA_FLAGS[*]}"
else
  echo "🖥️  有头模式: 通过云桌面/浏览器VNC/NoMachine查看渲染输出"
fi

# ============================================
#  四、可选：启动语音/NLU服务
# ============================================
SERVICE_PID=""
if [[ "$START_SERVICES" == "true" ]]; then
  echo "[1/2] 启动语音与NLU服务..."
  if [[ -f "services/server.py" ]]; then
    # 使用 isaaclab.sh 的 Python 解释器执行外部服务并非必要；
    # 服务通常与仿真解耦，这里直接用系统 python/conda 均可。
    python3 services/server.py > services.log 2>&1 &
    SERVICE_PID=$!
    echo "服务已启动 (PID: $SERVICE_PID) 日志: services.log"
    sleep 2
  else
    echo "⚠️  未找到 services/server.py，跳过"
  fi
fi

# ============================================
#  五、运行演示
# ============================================
cd "$(dirname "$0")"

echo "=========================================="
echo "启动鸡尾酒调制演示"
echo "=========================================="
echo "启动命令: ${PY_LAUNCH[*]} ${DEMO_SCRIPT_PATH} ${EXTRA_FLAGS[*]}"
echo ""

# 运行：优先 isaaclab.sh -p <demo.py>；否则 python.sh <demo.py>
"${PY_LAUNCH[@]}" "${DEMO_SCRIPT_PATH}" "${EXTRA_FLAGS[@]}"

# ============================================
#  六、清理
# ============================================
if [[ -n "${SERVICE_PID}" ]]; then
  echo ""
  echo "正在停止服务 (PID: $SERVICE_PID)..."
  kill "$SERVICE_PID" 2>/dev/null || true
fi

echo ""
echo "✅ 演示结束"
