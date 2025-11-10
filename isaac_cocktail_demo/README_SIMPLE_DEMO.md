# 简化的鸡尾酒调制演示

这是一个简化的鸡尾酒调制机器人演示，使用固定位置的酒瓶，支持语音/文本输入，能够根据配方完成调制任务并生成仿真视频。

## 功能特点

- ✅ **固定位置配置**：无需物品识别，使用预定义的酒瓶位置
- ✅ **语音/文本输入**：支持语音识别或直接文本输入命令
- ✅ **配方执行**：根据 `config/recipes.yaml` 中的配方自动执行调制步骤
- ✅ **视频录制**：可选择录制仿真过程为视频文件

## 快速开始

### 1. 环境要求

- Isaac Sim 2023.1.1 或更高版本
- Python 3.7+（用于运行服务）
- 可选：Whisper 模型（用于语音识别）

### 2. 运行演示

#### 方式一：使用启动脚本（推荐）

```bash
cd /Users/apple/Desktop/cocktailbot_ws/isaac_cocktail_demo
chmod +x run_simple_demo.sh
./run_simple_demo.sh
```

#### 方式二：手动运行

1. 启动服务（可选，如果使用语音识别）：
```bash
conda run -n isaac_demo python services/server.py > services.log 2>&1 &
```

2. 运行演示：
```bash
${ISAAC_DIR}/python.sh isaac_app/simple_demo.py
```

### 3. 使用说明

1. **选择输入方式**：
   - 选项1：文本输入（直接输入命令，如"来一杯长岛冰茶"）
   - 选项2：语音输入（需要麦克风，录音5秒）

2. **输入命令示例**：
   - "来一杯长岛冰茶"
   - "长岛冰茶，加冰"
   - "我要一杯长岛"

3. **选择是否录制视频**：
   - 输入 `y` 录制视频
   - 输入 `n` 或直接回车仅进行仿真

4. **观看执行过程**：
   - 机器人会自动抓取每个配料瓶
   - 移动到杯子上方进行倾倒
   - 完成后返回安全位置

## 配置说明

### 酒瓶位置

酒瓶位置在 `isaac_app/simple_demo.py` 中定义：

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

### 配方配置

配方在 `config/recipes.yaml` 中定义，例如长岛冰茶：

```yaml
long_island_iced_tea:
  cn_names: ["长岛冰茶", "长岛", "长岛冰"]
  ingredients:
    - vodka
    - gin
    - rum_white
    - tequila
    - triple_sec
    - cola
    - lemon_juice
  steps:
    - { action: "pour", ingredient: "vodka", volume_ml: 15 }
    - { action: "pour", ingredient: "gin", volume_ml: 15 }
    # ... 更多步骤
```

## 工作流程

1. **命令输入** → 用户通过语音或文本输入命令
2. **命令解析** → NLU服务解析命令，识别饮品类型
3. **配方加载** → 从配置文件加载对应配方
4. **场景初始化** → 初始化Isaac Sim场景和机器人
5. **任务执行** → 按配方步骤依次：
   - 移动到酒瓶位置
   - 抓取酒瓶
   - 移动到杯子上方
   - 倾倒配料
   - 放回酒瓶
6. **完成** → 返回安全位置，可选择保存视频

## 文件结构

```
isaac_cocktail_demo/
├── isaac_app/
│   ├── simple_demo.py          # 主演示脚本
│   ├── scene_setup.py          # 场景构建
│   ├── motion_planner.py       # 运动规划（原版）
│   └── ...
├── services/
│   ├── server.py               # 服务端（ASR/NLU）
│   ├── asr_whisper.py          # 语音识别
│   └── nlu.py                  # 自然语言理解
├── config/
│   ├── recipes.yaml            # 配方配置
│   └── classes.yaml            # 类别配置
└── run_simple_demo.sh          # 启动脚本
```

## 注意事项

1. **Isaac Sim路径**：请确保 `run_simple_demo.sh` 中的 `ISAAC_DIR` 路径正确
2. **服务依赖**：如果NLU服务未启动，会使用本地简单解析
3. **视频录制**：视频录制功能取决于Isaac Sim版本和配置
4. **性能**：首次运行可能需要加载模型和场景，请耐心等待

## 扩展功能

- 添加更多饮品配方到 `config/recipes.yaml`
- 调整酒瓶位置以适应实际场景
- 修改倾倒时间和角度以控制配料量
- 添加更多动作（如加冰、搅拌等）

## 故障排除

1. **无法连接NLU服务**：检查服务是否启动，或使用文本输入模式
2. **机器人不移动**：检查Isaac Sim是否正确加载，场景是否初始化
3. **视频录制失败**：某些Isaac Sim版本可能不支持，可跳过录制功能

## 许可证

请参考项目主许可证文件。

