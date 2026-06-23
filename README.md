# 3D Gaussian Splatting — figure_A 重建仓库

从手机照片生成 3DGS 模型的完整流程，包含环境配置、脚本、示例照片与模型下载链接。

## 仓库结构

```
3Dassets/
├── README.md
├── requirements.txt          # Python 依赖
├── setup_env.sh              # 一键安装环境 + 编译 CUDA 扩展
├── .gitignore
├── pictures/                 # 原始照片（001.jpg … 084.jpg）
├── figure_A/
│   └── input/.gitkeep        # 运行 prepare_input.py 后生成 0001.jpg …
├── scripts/
│   ├── convert_heic.py       # HEIC → JPG
│   ├── prepare_input.py      # pictures → figure_A/input
│   ├── run_colmap.py         # COLMAP（兼容 3.4）
│   ├── train.py              # 3DGS 训练
│   ├── render.py             # 渲染对比
│   └── run_pipeline.sh       # 全流程一键脚本
└── external/                 # git clone 后生成（见 setup_env.sh）
    └── gaussian-splatting/
```

**训练后生成（已在 `.gitignore` 中，需本地重新跑）：**

```
figure_A/input/*.jpg          # 由 pictures/ 复制并重命名得到
figure_A/images/              # COLMAP 去畸变图
figure_A/sparse/0/            # SfM 相机与点云
output/figure_A_3dgs/         # 训练输出与渲染图
```

---

## 环境要求

| 组件 | 版本 / 说明 |
|------|-------------|
| GPU | NVIDIA，建议 ≥ 8 GB 显存 |
| CUDA | 11.6（与 PyTorch cu116 匹配） |
| COLMAP | `apt install colmap`（本流程在 3.4 上验证） |
| Python | 3.8+ |
| Git | 用于克隆 gaussian-splatting |

### 安装

```bash
cd 3Dassets

# 系统依赖（Ubuntu）
sudo apt-get install -y colmap

# Python 环境 + 官方仓库 + CUDA 扩展
bash setup_env.sh
source .venv/bin/activate

export GS_ROOT=$PWD/external/gaussian-splatting   # scripts 默认路径
```

手动安装亦可：

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export CUDA_HOME=/usr/local/cuda-11.6
export PATH=$CUDA_HOME/bin:$PATH
pip install --no-build-isolation external/gaussian-splatting/submodules/simple-knn
pip install --no-build-isolation external/gaussian-splatting/submodules/diff-gaussian-rasterization
```

---

## 上传 / 克隆后首次使用

```bash
cd 3Dassets
bash setup_env.sh
source .venv/bin/activate
export GS_ROOT=$PWD/external/gaussian-splatting

# 从 pictures/ 生成 figure_A/input/
python scripts/prepare_input.py

# 如需查看最终 3DGS 点云，请从 README 的模型链接下载 point_cloud.ply
```

## 快速开始（全流程）

```bash
source .venv/bin/activate
export GS_ROOT=$PWD/external/gaussian-splatting

# 一键：准备 input → COLMAP → 训练 30000 步 → 渲染
bash scripts/run_pipeline.sh

# 自定义 GPU / 迭代次数
GPU=0 ITERATIONS=30000 bash scripts/run_pipeline.sh
```

---

## 分步执行

### 1. HEIC 转 JPG（可选）

```bash
python scripts/convert_heic.py --remove-heic
```

### 2. 整理 input 目录

```bash
python scripts/prepare_input.py
# 输出：figure_A/input/0001.jpg …
```

### 3. COLMAP

```bash
python scripts/run_colmap.py -s figure_A --no_gpu
```

成功后应有：

```
figure_A/sparse/0/cameras.bin
figure_A/sparse/0/images.bin
figure_A/sparse/0/points3D.bin
```

> `run_colmap.py` 已修复 COLMAP 3.4 的 `--export_path` 兼容问题。

### 4. 训练（30000 iter）

```bash
python scripts/train.py --iterations 30000 --gpu 0
```

输出：`output/figure_A_3dgs/point_cloud/iteration_30000/point_cloud.ply`

### 5. 渲染

```bash
python scripts/render.py --gpu 0
```

对比查看：

```
output/figure_A_3dgs/train/ours_30000/renders/   # 模型渲染
output/figure_A_3dgs/train/ours_30000/gt/        # 原图
```

---

## 已交付模型

训练好的 3DGS 点云模型不直接放入 GitHub 仓库，已上传至 Google Drive：

- 模型文件：`point_cloud.ply`
- 训练步数：30000 iterations
- 指标：PSNR ≈ 34.2
- 下载链接：https://drive.google.com/file/d/1aFYwrAPcDiuAMl4tLKEm1vpm3VVHrv6R/view?usp=sharing

下载后的 `point_cloud.ply` 可用 MeshLab / Blender 打开。若要用官方 3DGS 渲染脚本渲染，需要重新跑训练生成完整 `output/figure_A_3dgs/` 目录，或将点云放回对应的 3DGS 输出结构中。

---

## 数据说明

- **输入**：84 张 iPhone 照片，COLMAP 成功注册 **62** 个视角
- **场景**：菠萝头玩偶 + 桌面 + 背景（3DGS 会重建全部可见内容）
- 若只要物体：训练前需抠图换白底，并加 `--white_background`

---

## 加速 COLMAP

84 张 4032×3024 全分辨率 CPU 匹配约需 **数小时**。可在放入 `input/` 前将长边缩至 1920：

```bash
# 示例（ImageMagick）
for f in figure_A/input/*.jpg; do
  convert "$f" -resize "1920x1920>" "$f"
done
```

---

## 常见问题

| 问题 | 处理 |
|------|------|
| `Numpy is not available` | `pip install 'numpy<2'` |
| CUDA 版本不匹配 | 使用 `torch==1.12.1+cu116` + `CUDA_HOME=/usr/local/cuda-11.6` |
| Mapper `--output_path` 报错 | 使用本仓库 `scripts/run_colmap.py` |
| GPU OOM | `python scripts/train.py --gpu <空闲GPU>` |

---

## 发布为 Git 仓库

```bash
cd 3Dassets
git init
git add README.md requirements.txt setup_env.sh .gitignore scripts/ pictures/ figure_A/input/.gitkeep
git commit -m "Add 3DGS figure_A pipeline and trained model"
```

> `pictures/` 约 181 MB。模型权重/点云文件通过 Google Drive 分发，避免 GitHub 单文件限制，也方便在实验报告中统一引用下载链接。

---

## 参考

- [3D Gaussian Splatting](https://github.com/graphdeco-inria/gaussian-splatting)
- SIGGRAPH 2023: *3D Gaussian Splatting for Real-Time Radiance Field Rendering*
