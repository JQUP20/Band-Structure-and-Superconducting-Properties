# 快速开始指南

本指南将帮助您快速上手使用本项目。

## 安装步骤

### 1. 克隆仓库

```bash
git clone <repository-url>
cd Band-Structure-and-Superconducting-Properties
```

### 2. 创建虚拟环境（推荐）

```bash
# 使用venv
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 使用conda
conda create -n superconductor python=3.9
conda activate superconductor
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 验证安装

```bash
python -c "import numpy, scipy, matplotlib, ase; print('安装成功！')"
```

## 基本使用

### 方法1: 使用主程序

主程序提供命令行界面，最简单易用。

#### 完整分析（推荐新手）

```bash
python main.py -e Pb -m full
```

这将：
- 计算能带结构
- 计算态密度
- 预测超导临界温度
- 生成所有可视化图表
- 创建分析报告

#### 仅计算能带结构

```bash
python main.py -e Pb -m band
```

#### 仅预测临界温度

```bash
python main.py -e Pb -m tc
```

#### 查看帮助

```bash
python main.py --help
```

### 方法2: 运行示例脚本

示例脚本展示了更详细的使用方法。

#### 铅能带结构计算

```bash
python examples/pb_band_structure.py
```

#### 铅超导临界温度预测

```bash
python examples/pb_tc_prediction.py
```

#### 多材料对比

```bash
python examples/compare_materials.py
```

### 方法3: 在Python代码中使用

```python
from src.band_structure import BandStructureCalculator
from src.superconductor import SuperconductorAnalyzer

# 创建计算器
calc = BandStructureCalculator('Pb')

# 构建结构并计算能带
calc.build_structure()
calc.calculate_band_structure()

# 绘制能带图
calc.plot_band_structure()

# 超导分析
analyzer = SuperconductorAnalyzer('Pb')
results = analyzer.analyze_superconductivity()

print(f"预测的Tc: {results['tc_predicted']:.2f} K")
```

## 输出文件

所有结果默认保存在 `results/` 目录：

### 图像文件（PNG）

- `*_band_structure.png` - 能带结构图
- `*_dos.png` - 态密度图
- `*_combined.png` - 综合分析图（能带+DOS）
- `*_tc_vs_lambda.png` - Tc随λ变化曲线
- `*_fermi_surface.png` - 费米面截面
- `*_phase_diagram.png` - 超导相图

### 数据文件

- `*_band_data.txt` - 能带数据（文本格式）
- `*_report.txt` - 分析报告

## 常见任务

### 1. 计算不同材料

```bash
# 铝
python main.py -e Al -m full

# 铅
python main.py -e Pb -m full
```

### 2. 使用不同的Tc预测方法

```bash
# McMillan公式（默认）
python main.py -e Pb -m tc --method mcmillan

# Allen-Dynes公式（强耦合修正）
python main.py -e Pb -m tc --method allen-dynes
```

### 3. 自定义输出目录

```bash
python main.py -e Pb -m full -o my_results
```

### 4. 比较多种材料

```bash
python examples/compare_materials.py
```

这将生成多材料对比图表。

## 结果解读

### 能带结构图

- **横轴**: k空间路径（高对称点）
- **纵轴**: 能量（相对于费米能级）
- **红色虚线**: 费米能级（E=0）
- **蓝色曲线**: 能带
- **穿越费米面的能带**: 贡献导电电子

### 态密度图

- **横轴**: 态密度 N(E)
- **纵轴**: 能量
- **红点**: 费米能级处态密度 N(EF)
- **意义**: N(EF) 越大，超导性通常越强

### 临界温度预测

报告会显示：

```
预测值 Tc = 7.19 K (mcmillan)
实验值 Tc = 7.20 K
相对误差 = 0.1%
```

- **相对误差 < 10%**: 预测很准确
- **相对误差 10-30%**: 预测合理
- **相对误差 > 30%**: 可能需要更精确的方法

### Tc vs λ 曲线

展示了电声耦合常数对临界温度的影响：

- λ 增大 → Tc 增大
- 但增长不是线性的
- 库仑排斥（μ*）会抑制Tc

## 常见问题

### Q1: 图像不显示怎么办？

在服务器或无图形界面环境中，matplotlib可能无法显示窗口。解决方法：

```python
# 在脚本开头添加
import matplotlib
matplotlib.use('Agg')  # 使用非交互后端
```

所有图像仍会保存到文件。

### Q2: 如何添加新材料？

需要在源代码中添加材料参数：

1. 编辑 `src/band_structure.py` 的 `MATERIAL_PARAMS`
2. 编辑 `src/superconductor.py` 的 `SUPERCONDUCTOR_PARAMS`

示例：

```python
MATERIAL_PARAMS = {
    'NewElement': {
        'lattice_constant': 4.0,
        'structure': 'fcc',
        'atomic_number': 50,
        'valence_electrons': 4,
        'fermi_energy': 10.0,
        'hopping': -1.8,
        'onsite': 0.0,
    }
}
```

### Q3: 预测的Tc与实验差异很大？

可能原因：

1. **简化模型**: 本项目使用紧束缚近似，不是真正的DFT
2. **参数估计**: λ和μ*的估算可能不准确
3. **材料特性**: 某些材料可能不适合McMillan公式（如强关联材料）

改进方法：
- 使用实验λ值: `analyzer.predict_tc_mcmillan(lambda_ep=1.55)`
- 尝试Allen-Dynes公式: `--method allen-dynes`
- 使用专业DFT软件（VASP、Quantum ESPRESSO）

### Q4: 如何获得更精确的结果？

本项目是教学和快速评估工具。要获得研究级精度：

1. 使用专业DFT软件：
   - [Quantum ESPRESSO](https://www.quantum-espresso.org/)
   - [VASP](https://www.vasp.at/)
   - [ABINIT](https://www.abinit.org/)

2. 计算声子谱和电声耦合

3. 求解Eliashberg方程

### Q5: 能计算高温超导体吗？

不能。McMillan/Allen-Dynes公式仅适用于：

- 常规BCS超导体
- 电声耦合机制
- Tc < 40 K（通常）

高温超导体（铜氧化物、铁基等）需要其他理论。

## 学习资源

### 推荐阅读

1. **入门**
   - Ashcroft & Mermin: *Solid State Physics*
   - Kittel: *Introduction to Solid State Physics*

2. **超导理论**
   - Tinkham: *Introduction to Superconductivity*
   - de Gennes: *Superconductivity of Metals and Alloys*

3. **DFT方法**
   - Martin: *Electronic Structure*
   - Kaxiras: *Atomic and Electronic Structure of Solids*

### 在线课程

- [MIT OpenCourseWare: Solid State Physics](https://ocw.mit.edu/)
- [Coursera: Quantum Mechanics](https://www.coursera.org/)

### 工具和数据库

- [Materials Project](https://materialsproject.org/) - 材料数据库
- [ASE](https://wiki.fysik.dtu.dk/ase/) - 原子模拟环境
- [Pymatgen](https://pymatgen.org/) - Python材料基因组

## 下一步

1. ✅ 运行示例脚本熟悉工具
2. 📊 尝试分析不同材料
3. 📖 阅读 `docs/THEORY.md` 了解理论
4. 🔧 修改参数观察变化
5. 🚀 扩展代码添加新功能

## 获取帮助

- 查看详细文档: `docs/`
- 查看源代码注释
- 提交Issue到GitHub仓库

祝您使用愉快！
