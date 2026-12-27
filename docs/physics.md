# BSP 物理碰撞

`src/phy.py` 为地图的第 29 号数据块 `LUMP_PHYSCOLLIDE` 生成未压缩二进制。用于门、按钮、落地武器等物理交互。玩家移动还依赖 BSP 自身的平面、笔刷和叶节点。物理数据的离线解析通过后，仍需在游戏里核验碰撞。

## 接口

```python
from src import phy

world = [(0, 0, -32, 512, 512, 0)]
button = [(-16, -4, -12, 16, 4, 12)]
data = phy.generate([world, button])
print(phy.verify(data))
```

输入每项对应一个 BSP 模型，首项为世界。每个盒子依次提供局部坐标的最小 XYZ、最大 XYZ，单位为 HU。输入展开后的次序必须与 BSP 笔刷表一致，凸体数据会按此顺序绑定编号。传入零厚度、倒置或无穷坐标会导致构建失败。

## 生成范围

- 每个长方体独立生成 8 角点和 12 个外向三角面，写入反向半边偏移和对面索引。使用 `(x, -z, y) × 0.0254` 转换为 IVP 米制坐标。相同角点在同一物理块内复用。
- 每个物理块有独立的边界体积树、质心、对角转动惯量和包围球。世界几何按 `staticsolid` 编码。实体按 `solid` 编码，足够宽的轴向内缩 0.5 HU，狭薄轴保留原厚度。物理表面使用混凝土和默认材质。
- 范围限于轴对齐实心笔刷。池水只要作为实心平面传入就会产生实心碰撞。没有流体浮力、位移地形、斜面、按贴图细分的物理表面或静态模型外壳。反复交叠的盒体按各自体积估算质量，适合静态建筑和受控运动实体。

## 核验记录

`phy.verify` 从二进制重读模型块，检查树偏移、全部叶节点、三角面和双向半边、刷子编号、材质脚本结尾和终止标记。开发时用 `bsp_tool` 独立解析了含 5,000 和 8,200 个世界盒体的合成测试。另用独立读取脚本核对了合成盒体的外法线、包围球和逐节点包围盒，及公开地图的三角半边编码。测试没有调用游戏的 VPhysics DLL。

格式按 Valve SDK 的 [VBSP 物理模型写入逻辑](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/utils/vbsp/ivp.cpp) 和 [BSPLIB 碰撞数据头](https://github.com/ValveSoftware/source-sdk-2013/blob/master/src/utils/common/bsplib.cpp) 实现。外层读取参考 [bsp_tool](https://github.com/snake-biscuits/bsp_tool/blob/master/bsp_tool/branches/valve/physics.py)。IVPS 位字段、坐标转换和树指针依据 [VPhysics-Jolt 的兼容读取器](https://github.com/misyltoad/VPhysics-Jolt/blob/main/vphysics_jolt/vjolt_collide.cpp) 核对。用 [Tank Arena 1.3](https://github.com/obez/l4d2-tank-arena/releases/tag/v1.3) 做格式对照，没有移植其中的几何或资源。
