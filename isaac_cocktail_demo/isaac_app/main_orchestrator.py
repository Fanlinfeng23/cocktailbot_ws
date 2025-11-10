import os, time, yaml
from omni.isaac.core import World
from scene_setup import SceneBuilder
from motion_planner import MotionPlanner
from pouring_controller import PouringController
from perception_bridge import PerceptionBridge
from omni.isaac.core.utils.rotations import euler_angles_to_quat
import numpy as np

# 保存相机图片函数
def save_camera_image(cam, path):
    img = cam.get_rgba()
    import matplotlib.pyplot as plt
    plt.imsave(path, img[..., :3])

def choose_object_from_detections(dets, label_keywords=("bottle",), prefer=None):
    # 简化：从 YOLO 检测中选最匹配的第一个
    objs = dets["objects"]
    for o in objs:
        name = o["name"].lower()
        if any(k in name for k in label_keywords):
            if prefer is None or prefer in name:
                return o
    return None

def bbox_center_in_cam(bbox, W, H, Z_est=0.8):
    # 假设 pinhole，简化：将像素中心映射为工作台上的近似坐标（演示可用；真实应用需相机标定+点云）
    x1,y1,x2,y2 = bbox
    cx = (x1+x2)/2/W
    cy = (y1+y2)/2/H
    # 这里把像素比值线性映射到桌面坐标附近（演示近似）
    X = 0.55 + (cx-0.5)*0.40
    Y = (0.5-cy)*0.40
    Z = 0.80
    return [X,Y,Z]

def main(text_cmd=None):
    world = World(stage_units_in_meters=1.0)
    world.scene.add_default_ground_plane()
    builder = SceneBuilder(world)
    builder.build()
    world.reset()

    franka = builder.franka
    cam = builder.cam

    mp = MotionPlanner(franka, world)
    pour = PouringController(franka, world)
    bridge = PerceptionBridge()

    # 1) 语音 / 文本指令
    if text_cmd is None:
        # 演示：无需麦克风，直接用示例文本
        text_cmd = "来一杯长岛冰茶，加冰，谢谢"
    parsed = bridge.nlu(text_cmd)
    assert parsed["ok"], f"无法理解饮品: {parsed}"

    drink_key = parsed["drink"]
    with open("config/recipes.yaml","r",encoding="utf-8") as f:
        recipes = yaml.safe_load(f)
    recipe = recipes["drinks"][drink_key]
    print("解析到饮品：", drink_key)

    # 2) 感知：拍照 + 识别
    img_path = "shot.png"
    for _ in range(5):
        world.step(render=True)
    save_camera_image(cam, img_path)
    dets = bridge.detect_once(img_path)

    # 3) 定位目标杯子与第一个原料瓶
    glass_label = recipe["glass"]
    glass_obj = choose_object_from_detections(dets, ("glass","cup"), prefer="highball")
    if glass_obj is None:
        print("未检测到杯子，高球杯用默认位置")
        glass_pos = [0.85,0.0,0.80]
    else:
        glass_pos = bbox_center_in_cam(glass_obj["bbox"], dets["width"], dets["height"])

    # 取第一个原料尝试倒（演示一个步骤，实际按 steps 循环）
    first_ing = recipe["steps"][0]["ingredient"]
    bottle = choose_object_from_detections(dets, ("bottle",), prefer=first_ing.split("_")[0])
    if bottle is None:
        print("未检测到对应酒瓶，用默认酒瓶位置")
        bottle_pos = [0.72, -0.05, 0.80]
    else:
        bottle_pos = bbox_center_in_cam(bottle["bbox"], dets["width"], dets["height"])

    # 4) 抓取：到达瓶子上方 → 下探 → 夹紧
    approach = np.array(bottle_pos) + np.array([0,0,0.15])
    grasp    = np.array(bottle_pos) + np.array([0,0,0.02])
    quat_down = euler_angles_to_quat(np.array([np.pi, 0, 0]))  # 掌心向下

    traj1 = mp.move_ee_linear(approach, quat_down, steps=180)
    mp.exec_traj(traj1)
    mp.open_gripper(0.08)

    traj2 = mp.move_ee_linear(grasp, quat_down, steps=120)
    mp.exec_traj(traj2)
    mp.close_gripper()

    # 5) 移动到杯子上方 → 倾倒 → 复位
    pour_above = np.array(glass_pos) + np.array([-0.02, 0.0, 0.18])
    traj3 = mp.move_ee_linear(pour_above, quat_down, steps=220)
    mp.exec_traj(traj3)

    # 倾倒（演示：固定角度；若要体积控制，可结合流体或体素/时间-角度近似）
    pour.tilt(delta_rad=1.3, steps=180)
    # 等待若干帧模拟液体（若未启流体，可跳过）
    for _ in range(120):
        world.step(render=True)
    pour.untilt(delta_rad=1.3, steps=180)

    # 抬起并把瓶子放回
    retreat = pour_above + np.array([0,0,0.10])
    traj4 = mp.move_ee_linear(retreat, quat_down, steps=120)
    mp.exec_traj(traj4)

    # 返回瓶子位置上方，放回
    traj5 = mp.move_ee_linear(approach, quat_down, steps=180)
    mp.exec_traj(traj5)
    mp.open_gripper(0.08)

    print("Demo 完成：已完成第一步配料倾倒。可在 main 中循环 recipe['steps'] 实现完整调制。")

if __name__ == "__main__":
    # 可以传入命令行文本；此处直接跑默认的“长岛冰茶”
    main()
