# 西电 · 失联 · Xidian Blackout

《求生之路 2》自定义合作战役，1–4 人，从西安电子科技大学长安校区东门到北操场，共 **13 章**（保留原地图文件编号）。

整张战役由仓库里的 Python 工具链从校园测绘数据**程序化生成**：测绘格 → 建筑与街区几何 → 自研 BSP 编译器 → 材质贴图 → VScript 关卡脚本 → 打包 VPK；同时生成离线预览网页、路线图与楼位图册。

Steam 创意工坊：[Xidian Blackout Part 1](https://steamcommunity.com/sharedfiles/filedetails/?id=3862962805) · [Part 2](https://steamcommunity.com/sharedfiles/filedetails/?id=3862964215)（游玩需同时订阅并启用 Part 1、Part 2）

## 内容

- **13 章连续路线**：东门、校史馆、体育馆、网安大楼、家属区、丁香、南操场、活动中心、教学巨构、图书馆、礼仪广场钟楼、信远楼、校医院、竹园、老综新综、海棠、北操场
- **关卡机制**：供电送电、排水泵、挂锁破拆、警报消音、限时交稿、电梯换层、油桶发电、药箱交接、营救间、换章安全屋等（各章说明见 `docs/`）
- **12 间换章安全屋**，沿路有墙面文字、广播与彩蛋
- **零外部编译器**：BSP 由 `src/quickbsp.py` 直接生成，NAV 由 `navmesh.py` 生成
- **核验工具链**：`tools/check_*.py` 共 39 个离线核验脚本（几何、导航、门、招牌、网页等）

## 0.10.0 游玩变化

- 原第 7、8 章连成教学楼群与图书馆，原第 10、11 章连成信远楼、竹园与校医院。两段途中不再进安全屋或读图。菜单连续编号，控制台地图名依次为 `xd_signal1` 至 `xd_signal6`、`xd_signal8`、`xd_signal9`、`xd_signal11` 至 `xd_signal15`。
- 普通楼梯口有带封闭标志的铁网。寄给 707 的包裹仍在老综北二楼，肥嘟嘟仍在海棠 18 号楼七层。泳馆泵房、必要的室外连廊和取油平台保留通行。
- 按住 **Shift + R** 可以边走边看折图。图上北下南，蓝箭头随视线转动。开火或贴墙会收起地图。
- 北操场加油安排两轮战斗，每轮三拨各 6、8、8 名感染者，再出一只坦克。特殊成员计入每拨人数，队友倒地或被控会推迟下一批。收满 13 桶可以直接去西北门军车旁集合，无需等战斗结束。
- 集结后播放「707 末班校车」撤离镜头，随后进入战役统计。重开终章时清理上轮任务油桶，再呼叫电台重新开始。

## 仓库结构

```
src/        Python 生成器（src/xdu/ 为按楼栋与系统拆分的模块）、VScript (.nut)、素材
tools/      核验脚本 (check_*.py) 与网页生成 / 查看工具
docs/       工程说明、调研与各章设计文档、工具用到的数据
build/      engine-names.zip —— 构建必需的名字表（其余构建产物不入库）
```

模块分工、建模接口与代码地图见 [docs/工程说明.md](docs/工程说明.md) 与 [src/xdu/INTERFACE.md](src/xdu/INTERFACE.md)。

## 快速开始

环境：Windows 10/11，Python 3.10。

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -X utf8 src\rebuild.py              # 全量重建 → build/release100/
.\.venv\Scripts\python.exe -X utf8 tools\check_campaign.py     # 离线回归核验
```

- 产物在 `build\release100\`：`xd_signal.vpk`、`preview.html` 等网页、`verification.json`（含 VPK sha256）
- 本地试玩前请先停用旧版两个工坊包，避免同名地图覆盖。把 `xd_signal.vpk` 复制到 `Left 4 Dead 2\left4dead2\addons\`，游戏内“附加内容”启用，控制台 `map xd_signal1 coop`
- 运行须带 `-X utf8`；`rebuild.py` 要求 `__debug__` 开启（不要用 `-O`）；网页生成与核验需要本机 Edge
- 网页巡览、地理核验等更多命令见 [docs/工程说明.md](docs/工程说明.md)

## 版本

当前版本：**0.10.0**（`src/xdu/missions.py` 的 `VERSION`）

- 创意工坊为分包发布：Xidian Blackout Part 1、Part 2，两者需同时启用
- 每次构建的校验信息见 `build/release100/verification.json`（含 VPK sha256）

## 说明

- 构建与核验不会写入游戏目录
- 含私人照片的彩蛋素材仅按提供者的本机用途处理，公开分发前需另行核对授权
- `src/fonts/` 的 Long Cang、Ma Shan Zheng 使用 SIL OFL（见各自 `OFL.txt`）
- `src/survey.json` 的校园底图数据来自 © OpenStreetMap contributors（ODbL）
