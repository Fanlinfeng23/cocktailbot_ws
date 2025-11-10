#!/usr/bin/env python3
"""
简化的鸡尾酒调制演示程序
- 使用固定的酒瓶位置（无需物品识别）
- 支持文本命令输入（模拟语音输入）
- 完成完整的调制流程
- 自动录制仿真视频
"""

import os
import sys
import time
import yaml
import numpy as np
from omni.isaac.core import World
from omni.isaac.core.utils.rotations import euler_angles_to_quat
from omni.isaac.core.utils.types import ArticulationAction
from scene_setup import SceneBuilder
from motion_planner import MotionPlanner
from pouring_controller import PouringController

# 固定的酒瓶位置映射（相对于工作台中心）
BOTTLE_POSITIONS = {
    "vodka": [0.70, -0.15, 0.80],
    "gin": [0.72, -0.05, 0.80],
    "rum_white": [0.74, 0.05, 0.80],
    "tequila": [0.76, 0.15, 0.80],
    "triple_sec": [0.68, 0.15, 0.80],
    "cola": [0.66, -0.15, 0.80],
    "lemon_juice": [0.64, 0.10, 0.80],
}

# 杯子位置
GLASS_POSITION = [0.85, 0.00, 0.80]

# 简化的NLU解析
def parse_command(text):
    """解析文本命令，返回饮品名称"""
    text_lower = text.strip().lower()
    
    # 饮品名称映射
    drink_map = {
        "长岛冰茶": "long_island_iced_tea",
        "长岛": "long_island_iced_tea",
        "长岛冰": "long_island_iced_tea",
        "long island iced tea": "long_island_iced_tea",
        "long island": "long_island_iced_tea",
    }
    
    for key, value in drink_map.items():
        if key in text_lower:
            return value
    
    return None


class SimpleCocktailDemo:
    def __init__(self, world, recipes_path="config/recipes.yaml"):
        self.world = world
        self.recipes_path = recipes_path
        
        # 加载配方
        with open(recipes_path, "r", encoding="utf-8") as f:
            self.recipes = yaml.safe_load(f)
        
        # 初始化场景
        builder = SceneBuilder(world)
        builder.build()
        world.reset()
        
        self.franka = builder.franka
        self.cam = builder.cam
        
        # 初始化控制器
        self.mp = MotionPlanner(self.franka, world)
        self.pour = PouringController(self.franka, world)
        
        # 视频录制设置
        self.recording = False
        self.video_frames = []
        
    def start_recording(self):
        """开始录制视频"""
        self.recording = True
        self.video_frames = []
        print("开始录制视频...")
    
    def stop_recording(self, output_path="cocktail_demo.mp4"):
        """停止录制并保存视频"""
        self.recording = False
        if not self.video_frames:
            print("没有录制到视频帧")
            return
        
        try:
            import cv2
            # 获取第一帧的尺寸
            first_frame = self.video_frames[0]
            if len(first_frame.shape) == 3:
                h, w = first_frame.shape[:2]
            else:
                print("警告: 视频帧格式不正确")
                return
            
            # 使用H.264编码（更兼容）
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, 30.0, (w, h))
            
            if not out.isOpened():
                print(f"警告: 无法创建视频文件 {output_path}")
                return
            
            for frame in self.video_frames:
                # 确保帧格式正确
                if len(frame.shape) == 3:
                    # 转换RGBA到BGR（如果通道数是4）
                    if frame.shape[2] == 4:
                        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGBA2BGR)
                    elif frame.shape[2] == 3:
                        frame_bgr = frame
                    else:
                        continue
                    out.write(frame_bgr)
            
            out.release()
            print(f"视频已保存到: {output_path} ({len(self.video_frames)} 帧)")
        except ImportError:
            print("警告: 需要安装opencv-python来保存视频")
            print(f"已录制 {len(self.video_frames)} 帧")
            print("安装命令: pip install opencv-python")
        except Exception as e:
            print(f"保存视频时出错: {e}")
            import traceback
            traceback.print_exc()
    
    def step_and_record(self, render=True):
        """执行一步仿真并记录帧"""
        self.world.step(render=render)
        if self.recording and render:
            try:
                # 获取相机图像
                img = self.cam.get_rgba()
                if img is not None and img.size > 0:
                    # 转换为numpy数组（确保是uint8格式）
                    if isinstance(img, np.ndarray):
                        frame = img.copy()
                    else:
                        frame = np.array(img)
                    # 确保是uint8格式
                    if frame.dtype != np.uint8:
                        frame = (frame * 255).astype(np.uint8) if frame.max() <= 1.0 else frame.astype(np.uint8)
                    self.video_frames.append(frame)
            except Exception as e:
                pass  # 忽略录制错误，继续执行
    
    def move_to_position(self, target_pos, target_quat=None, steps=200):
        """移动到目标位置"""
        if target_quat is None:
            target_quat = euler_angles_to_quat(np.array([np.pi, 0, 0]))  # 掌心向下
        
        # 使用IK生成轨迹
        current = self.franka.end_effector.get_world_pose()
        p0, q0 = np.array(current.p), np.array(current.r)
        traj = []
        for i in range(steps):
            a = (i+1)/steps
            p = (1-a)*p0 + a*np.array(target_pos)
            q = target_quat
            success, joint_positions = self.mp.ik.solve(p, q)
            if success:
                traj.append(joint_positions)
        
        # 执行轨迹
        for q in traj:
            self.franka.apply_action(ArticulationAction(joint_positions=q))
            self.step_and_record()
    
    def pick_bottle(self, bottle_name):
        """抓取酒瓶"""
        if bottle_name not in BOTTLE_POSITIONS:
            print(f"警告: 未知酒瓶 {bottle_name}，使用默认位置")
            bottle_pos = [0.72, 0.0, 0.80]
        else:
            bottle_pos = BOTTLE_POSITIONS[bottle_name]
        
        print(f"抓取 {bottle_name}...")
        
        # 1. 移动到瓶子上方
        approach = np.array(bottle_pos) + np.array([0, 0, 0.15])
        quat_down = euler_angles_to_quat(np.array([np.pi, 0, 0]))
        self.move_to_position(approach, quat_down, steps=180)
        
        # 2. 打开夹爪
        self.franka.gripper.set_joint_positions([0.08/2, 0.08/2])
        for _ in range(15):
            self.step_and_record()
        
        # 3. 下降到抓取位置
        grasp = np.array(bottle_pos) + np.array([0, 0, 0.02])
        self.move_to_position(grasp, quat_down, steps=120)
        
        # 4. 闭合夹爪
        self.franka.gripper.clamp()
        for _ in range(20):
            self.step_and_record()
        
        # 5. 抬起
        self.move_to_position(approach, quat_down, steps=120)
        
        return approach, quat_down
    
    def pour_ingredient(self, bottle_name, volume_ml, glass_pos=GLASS_POSITION):
        """倾倒配料到杯子"""
        print(f"倾倒 {bottle_name} ({volume_ml}ml)...")
        
        # 移动到杯子上方
        pour_above = np.array(glass_pos) + np.array([-0.02, 0.0, 0.18])
        quat_down = euler_angles_to_quat(np.array([np.pi, 0, 0]))
        self.move_to_position(pour_above, quat_down, steps=220)
        
        # 倾倒（根据体积调整角度和时间）
        # 简化：固定角度，通过时间控制体积
        tilt_angle = 1.3  # 弧度
        pour_time = max(60, int(volume_ml / 2))  # 每2ml约1帧
        
        # 手动实现倾倒动作以支持录制
        q = self.franka.get_joint_positions()
        target = q.copy()
        target[self.pour.wrist_idx] += tilt_angle
        for i in range(180):
            a = (i+1)/180
            curr = q*(1-a) + target*a
            self.franka.apply_action(ArticulationAction(joint_positions=curr))
            self.step_and_record()
        
        # 等待倾倒时间
        for _ in range(pour_time):
            self.step_and_record()
        
        # 复位
        q_current = self.franka.get_joint_positions()
        target_untilt = q_current.copy()
        target_untilt[self.pour.wrist_idx] -= tilt_angle
        for i in range(180):
            a = (i+1)/180
            curr = q_current*(1-a) + target_untilt*a
            self.franka.apply_action(ArticulationAction(joint_positions=curr))
            self.step_and_record()
        
        return pour_above, quat_down
    
    def return_bottle(self, bottle_name, approach_pos, quat):
        """将酒瓶放回原处"""
        print(f"放回 {bottle_name}...")
        
        # 移动到瓶子上方
        self.move_to_position(approach_pos, quat, steps=180)
        
        # 打开夹爪
        self.franka.gripper.set_joint_positions([0.08/2, 0.08/2])
        for _ in range(15):
            self.step_and_record()
        
        # 抬起
        retreat = approach_pos + np.array([0, 0, 0.10])
        self.move_to_position(retreat, quat, steps=120)
    
    def make_cocktail(self, drink_name, record_video=True):
        """制作鸡尾酒"""
        if drink_name not in self.recipes["drinks"]:
            print(f"错误: 未知饮品 {drink_name}")
            return False
        
        recipe = self.recipes["drinks"][drink_name]
        print(f"\n开始制作: {drink_name}")
        print(f"配方: {recipe.get('ingredients', [])}")
        
        # 开始录制
        if record_video:
            self.start_recording()
        
        # 初始化姿态（移动到安全位置）
        safe_pos = [0.6, 0.0, 1.0]
        quat_safe = euler_angles_to_quat(np.array([np.pi, 0, 0]))
        self.move_to_position(safe_pos, quat_safe, steps=200)
        
        # 执行每个步骤
        for step in recipe.get("steps", []):
            ingredient = step.get("ingredient")
            volume = step.get("volume_ml", 15)
            action = step.get("action", "pour")
            
            if action == "pour":
                # 抓取酒瓶
                approach_pos, quat = self.pick_bottle(ingredient)
                
                # 倾倒
                pour_pos, _ = self.pour_ingredient(ingredient, volume)
                
                # 放回酒瓶
                self.return_bottle(ingredient, approach_pos, quat)
                
            elif action == "squeeze":
                # 挤压操作（如柠檬汁），简化处理
                print(f"挤压 {ingredient} ({volume}ml)...")
                approach_pos, quat = self.pick_bottle(ingredient)
                pour_pos, _ = self.pour_ingredient(ingredient, volume)
                self.return_bottle(ingredient, approach_pos, quat)
        
        # 返回安全位置
        self.move_to_position(safe_pos, quat_safe, steps=200)
        
        # 停止录制
        if record_video:
            self.stop_recording(f"{drink_name}_demo.mp4")
        
        print("\n调制完成！")
        return True


def main():
    """主函数"""
    import argparse
    parser = argparse.ArgumentParser(description="鸡尾酒调制演示")
    parser.add_argument("--command", type=str, default="长岛冰茶",
                       help="饮品命令（如：长岛冰茶）")
    parser.add_argument("--no-video", action="store_true",
                       help="不录制视频")
    parser.add_argument("--headless", action="store_true",
                       help="无头模式（不显示GUI）")
    
    args = parser.parse_args()
    
    # 创建世界
    world = World(stage_units_in_meters=1.0)
    
    # 解析命令
    drink_name = parse_command(args.command)
    if drink_name is None:
        print(f"错误: 无法识别命令 '{args.command}'")
        print("支持的命令: 长岛冰茶, 长岛, 长岛冰")
        return
    
    # 创建演示对象
    demo = SimpleCocktailDemo(world)
    
    # 执行调制
    demo.make_cocktail(drink_name, record_video=not args.no_video)
    
    # 保持运行以便查看结果
    if not args.headless:
        print("\n按 Ctrl+C 退出...")
        try:
            while world.is_playing():
                world.step(render=True)
        except KeyboardInterrupt:
            pass
    
    print("演示结束")


if __name__ == "__main__":
    main()

