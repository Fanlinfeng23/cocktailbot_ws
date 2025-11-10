import numpy as np
from omni.isaac.motion_generation import ArticulationKinematicsSolver
from omni.isaac.core.utils.types import ArticulationAction

class MotionPlanner:
    def __init__(self, franka, world):
        self.franka = franka
        self.world = world
        self.ik = ArticulationKinematicsSolver(self.franka, "panda_hand")  # 末端

    def move_ee_linear(self, target_pos, target_quat, steps=200):
        # 用 IK 做简单直线插补
        current = self.franka.end_effector.get_world_pose()
        p0, q0 = np.array(current.p), np.array(current.r)
        traj = []
        for i in range(steps):
            a = (i+1)/steps
            p = (1-a)*p0 + a*np.array(target_pos)
            # 四元数球插值可更严谨；这里简化
            q = target_quat
            success, joint_positions = self.ik.solve(p, q)
            if success:
                traj.append(joint_positions)
        return traj

    def exec_traj(self, traj, speed=1.0):
        for q in traj:
            self.franka.apply_action(ArticulationAction(joint_positions=q))
            self.world.step(render=True)

    def open_gripper(self, width=0.08):
        self.franka.gripper.set_joint_positions([width/2, width/2])
        for _ in range(15):
            self.world.step(render=True)

    def close_gripper(self):
        self.franka.gripper.clamp()
        for _ in range(20):
            self.world.step(render=True)
