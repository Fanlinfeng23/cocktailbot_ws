import numpy as np
from pxr import Gf

def euler_xyz_to_quat(rx, ry, rz):
    # 以弧度输入
    qx = Gf.Quatd(np.cos(rx/2), np.sin(rx/2),0,0)
    qy = Gf.Quatd(np.cos(ry/2), 0,np.sin(ry/2),0)
    qz = Gf.Quatd(np.cos(rz/2), 0,0,np.sin(rz/2))
    q = qz * qy * qx
    return Gf.Quatd(q.GetReal(), q.GetImaginary())

def pose(x,y,z, quat: Gf.Quatd):
    return (Gf.Vec3d(x,y,z), Gf.Quatd(quat.GetReal(), quat.GetImaginary()))
