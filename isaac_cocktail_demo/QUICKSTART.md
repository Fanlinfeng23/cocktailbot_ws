# 快速启动指南

## Ubuntu + Isaac Sim 运行步骤

### 1. 确认 Isaac Sim 安装

检查你的 Isaac Sim 安装路径，常见位置：
```bash
ls ~/.local/share/ov/pkg/isaac_sim-*
```

### 2. 配置运行脚本

编辑 `run_simple_demo.sh`，修改第5行的路径：
```bash
ISAAC_DIR="${HOME}/.local/share/ov/pkg/isaac_sim-2023.1.1"
```
改为你的实际路径。

### 3. 运行演示

```bash
# 进入项目目录
cd /path/to/isaac_cocktail_demo

# 添加执行权限（如果还没有）
chmod +x run_simple_demo.sh

# 运行默认演示（长岛冰茶）
./run_simple_demo.sh
```

### 4. 查看结果

- 仿真窗口会显示机器人调制过程
- 完成后会在当前目录生成视频文件：`long_island_iced_tea_demo.mp4`

## 常用命令

```bash
# 指定饮品命令
./run_simple_demo.sh --command "长岛冰茶"

# 不录制视频（更快）
./run_simple_demo.sh --no-video

# 无头模式（服务器环境）
./run_simple_demo.sh --headless
```

## 故障排除

### 找不到 Isaac Sim
- 检查 `ISAAC_DIR` 路径是否正确
- 确认 Isaac Sim 已正确安装

### 视频录制失败
```bash
# 手动安装 opencv-python
~/.local/share/ov/pkg/isaac_sim-2023.1.1/python.sh -m pip install opencv-python
```

### 模块导入错误
- 确保使用 Isaac Sim 的 `python.sh` 运行
- 不要使用系统 Python

## 支持的饮品

- **长岛冰茶** (`long_island_iced_tea`)
  - 命令: "长岛冰茶", "长岛", "长岛冰"

更多饮品可在 `config/recipes.yaml` 中添加。

