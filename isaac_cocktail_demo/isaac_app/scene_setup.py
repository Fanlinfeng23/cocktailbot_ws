import carb
from omni.isaac.core import World
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.core.utils.nucleus import get_assets_root_path
from omni.isaac.core.objects import DynamicObject
from omni.isaac.franka import Franka
from omni.isaac.sensor import Camera
from pxr import UsdGeom, Gf, UsdPhysics

class SceneBuilder:
    def __init__(self, world:World):
        self.world = world
        self.assets_root = get_assets_root_path()  # 需登录 Nucleus 或本地资产路径
        if self.assets_root is None:
            carb.log_error("Assets root not found. Login Omniverse Nucleus or set local asset path.")

    def build(self):
        # 地面/桌子
        from omni.isaac.core.prims import XFormPrim
        add_reference_to_stage(self.assets_root + "/Isaac/Environments/Simple_Room/simple_room.usd", "/World/Room")
        table_prim = add_reference_to_stage(self.assets_root + "/Isaac/Props/Workbenches/wood_table.usd", "/World/Table")
        XFormPrim("/World/Table").set_world_pose(position=[0.6,0.0,0.0], orientation=[1,0,0,0])

        # 机器人
        self.franka = self.world.scene.add(Franka(prim_path="/World/Franka",
                                                 name="franka",
                                                 position=[0.0,0.0,0.0],
                                                 orientation=[1,0,0,0]))

        # 相机（俯视桌面）
        self.cam = self.world.scene.add(Camera(prim_path="/World/Camera",
                                               name="cam_top",
                                               position=[0.6, 0.0, 1.1],
                                               orientation=[1,0,0,0],
                                               resolution=(1280,720),
                                               frequency=20.0))
        self.cam.set_world_pose([0.6,0.0,1.1], [0.7071, -0.7071, 0, 0])  # 朝下看

        # 简单放几个瓶子与杯子（用通用圆柱代替或引用资产）
        # 实际可替换为具体酒瓶 USD
        self._spawn_cylinder("/World/Bottles/vodka",  [0.7, -0.15, 0.78], radius=0.02, height=0.28)
        self._spawn_cylinder("/World/Bottles/gin",    [0.72, -0.05, 0.78], radius=0.02, height=0.28)
        self._spawn_cylinder("/World/Bottles/rum",    [0.74,  0.05, 0.78], radius=0.02, height=0.28)
        self._spawn_cylinder("/World/Bottles/tequila",[0.76,  0.15, 0.78], radius=0.02, height=0.28)
        self._spawn_cylinder("/World/Bottles/triple", [0.68,  0.15, 0.78], radius=0.02, height=0.28)
        self._spawn_cylinder("/World/Bottles/cola",   [0.66, -0.15, 0.78], radius=0.03, height=0.30)
        # 杯子（高球杯）
        self._spawn_cup("/World/Glass/highball", [0.85, 0.00, 0.78], radius=0.035, height=0.14)

    def _spawn_cylinder(self, path, pos, radius, height):
        add_reference_to_stage(self.assets_root + "/Isaac/Props/Blocks/cylinder.usd", path)
        prim = UsdGeom.Xform.Get(self.world.stage, path)
        from omni.isaac.core.prims import XFormPrim
        XFormPrim(path).set_world_pose(position=pos, orientation=[1,0,0,0])
        # 这里简单放置；若要严格尺寸可在 USD 修改

    def _spawn_cup(self, path, pos, radius, height):
        add_reference_to_stage(self.assets_root + "/Isaac/Props/Kitchenware/cup.usd", path)
        from omni.isaac.core.prims import XFormPrim
        XFormPrim(path).set_world_pose(position=pos, orientation=[1,0,0,0])
