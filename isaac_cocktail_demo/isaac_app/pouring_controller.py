import numpy as np
from omni.isaac.core.utils.types import ArticulationAction

class PouringController:
    def __init__(self, franka, world):
        self.franka = franka
        self.world = world
        # 手腕关节索引（panda_joint7 通常为末端旋转）
        self.wrist_idx = 6

    def tilt(self, delta_rad=1.2, steps=150):
        q = self.franka.get_joint_positions()
        target = q.copy()
        target[self.wrist_idx] += delta_rad
        for i in range(steps):
            a = (i+1)/steps
            curr = q*(1-a) + target*a
            self.franka.apply_action(ArticulationAction(joint_positions=curr))
            self.world.step(render=True)

    def untilt(self, delta_rad=1.2, steps=150):
        self.tilt(-delta_rad, steps)
