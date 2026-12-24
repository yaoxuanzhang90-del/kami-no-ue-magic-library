# 纸上的魔法使 · 游行寺家魔法图书馆

用 Blender 5.3.1 打开 [GrandTour 场景](outputs/BlenderStudio/shots/Yugyouji_MagicLibrary_GrandTour.blend)，可直接查看和编辑图书馆、宅邸、庭院与岛屿。场景较大，建议先用实体着色浏览。只检查空间布局时，可打开 [Layout](outputs/BlenderStudio/shots/Yugyouji_Layout.blend)。

## 模型和贴图

| 目录 | 内容 |
| --- | --- |
| [shots](outputs/BlenderStudio/shots/) | 布局、初版母版、两版空间调整、庭院版和 GrandTour 共六个场景，保留场景自带的相机、灯光与动画 |
| [exports](outputs/BlenderStudio/exports/) | 七个 GLB 几何分区，使用 KHR_mesh_quantization 扩展。完整材质请以 Blender 场景为准 |
| [assets](outputs/BlenderStudio/assets/) | 材质贴图、装饰画、烫金图案、书页、地毯和世界索引 |
| [builders](outputs/BlenderStudio/builders/) | 建筑、家具、植被、材质与场景装配脚本 |
| [validation](outputs/BlenderStudio/validation/) | 三个用于工程检查的校准样本 |

## 打开与检查

保留目录结构，直接打开场景即可。若要运行检查，在 [BlenderStudio](outputs/BlenderStudio/) 目录执行下列命令。详见[操作手册](outputs/BlenderStudio/操作手册.md)和[制作规约](outputs/BlenderStudio/AGENTS.md)。

~~~powershell
python -B studio.py init
python -B studio.py doctor
python -B studio.py check shots/Yugyouji_MagicLibrary_GrandTour.blend
~~~

脚本构建可能写入同名场景，建议在工作副本内运行。部分纹理生成脚本依赖本地字体，现有贴图可直接使用。

## 版本与校验

主分支已包含当前工程。早期模型与检查样本的历史版本单独存放在 **Releases** 的 library-archive-1 中。各 ZIP 可独立解压到同一仓库根目录，合并后得到 outputs/BlenderStudio/versions/。在 BlenderStudio 目录执行 `python -B studio.py recover 版本ID` 可将所选版本恢复到新目录。

[模型素材来源](ASSETS.md) · [历史版本索引](HISTORY.md) · [主分支文件校验值](SHA256SUMS) · [历史分卷校验值](versions.sha256)
