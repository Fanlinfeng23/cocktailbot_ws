# 鸡尾酒调制机器人演示 (Isaac Sim)

这是一个基于 NVIDIA Isaac Sim 的鸡尾酒调制机器人演示程序。机器人可以根据语音/文本命令，自动识别任务并完成特定鸡尾酒的调制。

## 功能特点

- ✅ **固定位置映射**: 使用预定义的酒瓶位置，无需复杂的物品识别
- ✅ **文本命令解析**: 支持中文命令（如"长岛冰茶"）
- ✅ **完整调制流程**: 自动抓取、倾倒、放回酒瓶
- ✅ **视频录制**: 自动录制仿真过程为MP4视频
- ✅ **简化设计**: 无需外部服务，单文件运行

## 系统要求

- **操作系统**: Ubuntu 20.04 / 22.04
- **Isaac Sim**: 2023.1.0 或更高版本
- **Python**: 3.7+ (Isaac Sim 自带)
- **依赖包**: 
  - PyYAML
  - opencv-python (用于视频录制)

## 安装步骤

### 1. 安装 Isaac Sim

如果还没有安装 Isaac Sim，请按照 [NVIDIA Isaac Sim 官方文档](https://docs.omniverse.nvidia.com/app_isaacsim/app_isaacsim/install_workstation.html) 进行安装。

常见安装路径：
- `~/.local/share/ov/pkg/isaac_sim-2023.1.1`
- `/usr/local/isaac_sim/isaac-sim`

### 2. 配置运行脚本

编辑 `run_simple_demo.sh`，修改 `ISAAC_DIR` 变量为你的 Isaac Sim 安装路径：

```bash
ISAAC_DIR="${HOME}/.local/share/ov/pkg/isaac_sim-2023.1.1"
```

### 3. 安装 Python 依赖

运行脚本会自动安装依赖，或手动安装：

```bash
# 使用 Isaac Sim 的 Python
~/.local/share/ov/pkg/isaac_sim-2023.1.1/python.sh -m pip install pyyaml opencv-python
```

## 使用方法

### 基本运行

```bash
# 给脚本添加执行权限
chmod +x run_simple_demo.sh

# 运行默认演示（长岛冰茶）
./run_simple_demo.sh
```

### 命令行参数

```bash
# 指定饮品命令
./run_simple_demo.sh --command "长岛冰茶"

# 不录制视频
./run_simple_demo.sh --no-video

# 无头模式（不显示GUI，适合服务器）
./run_simple_demo.sh --headless

# 组合使用
./run_simple_demo.sh --command "长岛冰茶" --no-video
```

### 直接使用 Python 运行

```bash
# 使用 Isaac Sim 的 Python 直接运行
~/.local/share/ov/pkg/isaac_sim-2023.1.1/python.sh isaac_app/simple_demo.py --command "长岛冰茶"
```

## 支持的饮品

当前支持的饮品定义在 `config/recipes.yaml` 中。默认支持：

- **长岛冰茶** (long_island_iced_tea)
  - 配料: 伏特加、金酒、白朗姆、龙舌兰、君度、可乐、柠檬汁

可以编辑 `config/recipes.yaml` 添加更多饮品配方。

## 工作流程

1. **命令解析**: 程序解析文本命令，识别要制作的饮品
2. **加载配方**: 从 `config/recipes.yaml` 加载对应饮品的配方
3. **执行调制**: 
   - 移动到安全位置
   - 对每个配料执行：抓取 → 移动到杯子上方 → 倾倒 → 放回
   - 返回安全位置
4. **视频录制**: 自动录制整个过程并保存为MP4文件

## 文件结构

```
isaac_cocktail_demo/
├── README.md                 # 本文件
├── run_simple_demo.sh        # 运行脚本
├── config/
│   ├── recipes.yaml          # 饮品配方配置
│   └── classes.yaml          # 物品类别配置
├── isaac_app/
│   ├── simple_demo.py        # 主演示程序 ⭐
│   ├── scene_setup.py        # 场景构建
│   ├── motion_planner.py     # 运动规划
│   └── pouring_controller.py # 倾倒控制
└── assets/                   # 3D资产文件
```

## 酒瓶位置配置

酒瓶位置在 `isaac_app/simple_demo.py` 中的 `BOTTLE_POSITIONS` 字典定义：

```python
BOTTLE_POSITIONS = {
    "vodka": [0.70, -0.15, 0.80],
    "gin": [0.72, -0.05, 0.80],
    "rum_white": [0.74, 0.05, 0.80],
    "tequila": [0.76, 0.15, 0.80],
    "triple_sec": [0.68, 0.15, 0.80],
    "cola": [0.66, -0.15, 0.80],
    "lemon_juice": [0.64, 0.10, 0.80],
}
```

可以根据实际场景调整这些位置。

## 输出文件

- **视频文件**: `{drink_name}_demo.mp4` (例如: `long_island_iced_tea_demo.mp4`)
- **日志**: 控制台输出执行过程

## 故障排除

### 1. 找不到 Isaac Sim

```
错误: 找不到 Isaac Sim 目录
```

**解决**: 检查并修改 `run_simple_demo.sh` 中的 `ISAAC_DIR` 路径。

### 2. 导入错误

如果遇到模块导入错误，确保：
- 在正确的目录下运行脚本
- Isaac Sim 已正确安装
- 使用 Isaac Sim 自带的 Python (`python.sh`)

### 3. 视频录制失败

如果视频录制失败，检查：
- 是否安装了 `opencv-python`: `pip install opencv-python`
- 是否有写入权限
- 磁盘空间是否充足

### 4. 机器人不移动

- 检查场景是否正确加载
- 查看控制台是否有错误信息
- 确保 Franka 机器人资产可用

## 扩展功能

### 添加新饮品

编辑 `config/recipes.yaml`，添加新饮品：

```yaml
drinks:
  new_drink:
    cn_names: ["新饮品"]
    ingredients:
      - vodka
      - gin
    steps:
      - { action: "pour", ingredient: "vodka", volume_ml: 30 }
      - { action: "pour", ingredient: "gin", volume_ml: 30 }
    glass: "highball_glass"
    ice: true
```

### 添加语音输入

可以集成语音识别服务，将语音转换为文本后传递给程序。

### 添加物品识别

可以集成 YOLO 等目标检测模型，动态识别酒瓶位置。

## 许可证

本项目仅供演示和学习使用。

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

