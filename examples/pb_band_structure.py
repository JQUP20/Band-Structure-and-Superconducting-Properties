#!/usr/bin/env python3
"""
铅（Pb）能带结构计算示例

计算并可视化铅的能带结构
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.band_structure import BandStructureCalculator
from src.utils import ensure_dir


def main():
    """主函数"""
    print("="*70)
    print("铅（Pb）能带结构计算")
    print("="*70)
    print()

    # 确保结果目录存在
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    ensure_dir(results_dir)

    # 1. 创建能带结构计算器
    print("步骤 1: 初始化能带结构计算器")
    calc = BandStructureCalculator('Pb')
    print()

    # 2. 构建晶体结构
    print("步骤 2: 构建铅的FCC晶体结构")
    atoms = calc.build_structure()
    print(f"  原子数: {len(atoms)}")
    print(f"  晶胞体积: {atoms.get_volume():.3f} Ų")
    print()

    # 3. 计算能带结构
    print("步骤 3: 计算能带结构")
    print("  使用紧束缚近似...")
    bands = calc.calculate_band_structure(num_bands=6)
    print(f"  能带数据形状: {bands.shape}")
    print()

    # 4. 分析能带特征
    print("步骤 4: 分析能带特征")
    info = calc.get_band_info()

    print(f"  晶格常数: {info['lattice_constant']:.3f} Å")
    print(f"  能带总数: {info['num_bands']}")
    print(f"  k点数量: {info['num_kpoints']}")
    print(f"  费米面穿越能带: {info['fermi_crossings']}")
    print(f"  能带宽度: {info['bandwidth']:.3f} eV")
    print(f"  能量范围: [{info['band_minimum']:.3f}, {info['band_maximum']:.3f}] eV")
    print()

    # 5. 计算有效质量
    print("步骤 5: 计算电子有效质量")
    crossings = calc.get_fermi_surface_crossings()
    if crossings:
        for band_idx in crossings[:2]:  # 只显示前两条
            m_eff = calc.calculate_effective_mass(band_index=band_idx, k_index=0)
            print(f"  能带 {band_idx}: m*/m_e ≈ {m_eff:.3f}")
    print()

    # 6. 绘制能带图
    print("步骤 6: 绘制能带结构图")
    save_path = os.path.join(results_dir, 'pb_band_structure.png')
    calc.plot_band_structure(
        save_path=save_path,
        energy_range=(-8, 8),
        show_fermi=True
    )
    print()

    # 7. 保存能带数据
    print("步骤 7: 保存能带数据")
    data_path = os.path.join(results_dir, 'pb_band_data.txt')
    calc.save_band_data(data_path)
    print()

    print("="*70)
    print("计算完成！")
    print(f"结果保存在: {results_dir}")
    print("="*70)


if __name__ == "__main__":
    main()
