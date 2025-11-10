#!/usr/bin/env python3
"""
铅（Pb）超导临界温度预测示例

计算铅的电子结构并预测超导临界温度
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.band_structure import BandStructureCalculator
from src.superconductor import SuperconductorAnalyzer
from src.visualization import Visualizer
from src.utils import ensure_dir


def main():
    """主函数"""
    print("="*70)
    print("铅（Pb）超导性质分析与临界温度预测")
    print("="*70)
    print()

    # 确保结果目录存在
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    ensure_dir(results_dir)

    # 1. 创建分析器
    print("步骤 1: 初始化超导分析器")
    analyzer = SuperconductorAnalyzer('Pb')
    print(f"  材料: {analyzer.element}")
    print(f"  实验临界温度: {analyzer.sc_params['experimental_tc']} K")
    print(f"  德拜温度: {analyzer.sc_params['debye_temp']} K")
    print()

    # 2. 计算能带结构
    print("步骤 2: 计算能带结构")
    analyzer.band_calc.build_structure()
    analyzer.band_calc.calculate_band_structure(num_bands=6)
    band_info = analyzer.band_calc.get_band_info()
    print(f"  已计算 {band_info['num_bands']} 条能带")
    print()

    # 3. 计算态密度
    print("步骤 3: 计算电子态密度（DOS）")
    energies, dos = analyzer.calculate_dos(
        energy_range=(-10, 10),
        num_points=500,
        smoothing=0.15
    )
    print(f"  能量点数: {len(energies)}")
    print()

    # 4. 计算费米能级处态密度
    print("步骤 4: 计算费米能级处态密度")
    n_ef = analyzer.calculate_fermi_dos()
    print()

    # 5. 绘制DOS图
    print("步骤 5: 绘制态密度图")
    dos_path = os.path.join(results_dir, 'pb_dos.png')
    analyzer.plot_dos(save_path=dos_path, show_fermi=True)
    print()

    # 6. 估算电声耦合常数
    print("步骤 6: 估算电声耦合常数")
    print("-" * 70)

    # 使用不同方法估算
    print("\n使用不同方法估算λ:")
    lambda_exp = analyzer.estimate_coupling_constant(method='experimental')
    lambda_emp = analyzer.estimate_coupling_constant(method='empirical')
    print()

    # 7. 预测临界温度（McMillan公式）
    print("步骤 7: 预测超导临界温度")
    print("-" * 70)

    print("\nMcMillan公式:")
    tc_mcmillan = analyzer.predict_tc_mcmillan(lambda_ep=lambda_exp)
    print(f"  预测 Tc = {tc_mcmillan:.2f} K")

    print("\nAllen-Dynes公式:")
    tc_allen_dynes = analyzer.predict_tc_allen_dynes(lambda_ep=lambda_exp)
    print(f"  预测 Tc = {tc_allen_dynes:.2f} K")

    tc_exp = analyzer.sc_params['experimental_tc']
    print(f"\n实验值: Tc = {tc_exp} K")

    error_mc = abs(tc_mcmillan - tc_exp) / tc_exp * 100
    error_ad = abs(tc_allen_dynes - tc_exp) / tc_exp * 100

    print(f"\nMcMillan相对误差: {error_mc:.1f}%")
    print(f"Allen-Dynes相对误差: {error_ad:.1f}%")
    print()

    # 8. 综合分析
    print("步骤 8: 综合超导性质分析")
    print("-" * 70)
    results = analyzer.analyze_superconductivity(
        method='mcmillan',
        lambda_ep=None  # 自动估算
    )

    # 9. 绘制Tc vs λ曲线
    print("步骤 9: 绘制Tc随λ变化曲线")
    tc_lambda_path = os.path.join(results_dir, 'pb_tc_vs_lambda.png')
    analyzer.plot_tc_vs_lambda(
        lambda_range=(0.5, 2.5),
        save_path=tc_lambda_path
    )
    print()

    # 10. 绘制综合分析图
    print("步骤 10: 绘制综合分析图（能带+DOS）")
    combined_path = os.path.join(results_dir, 'pb_combined_analysis.png')
    Visualizer.plot_combined_analysis(
        analyzer.band_calc,
        analyzer,
        save_path=combined_path
    )
    print()

    # 11. 绘制费米面
    print("步骤 11: 绘制费米面截面")
    fermi_path = os.path.join(results_dir, 'pb_fermi_surface.png')
    Visualizer.plot_fermi_surface_2d(
        analyzer.band_calc,
        band_index=2,
        kz=0.0,
        resolution=100,
        save_path=fermi_path
    )
    print()

    # 12. 绘制相图
    print("步骤 12: 绘制超导相图")
    phase_path = os.path.join(results_dir, 'pb_phase_diagram.png')
    Visualizer.plot_phase_diagram(save_path=phase_path)
    print()

    # 13. 生成汇总报告
    print("步骤 13: 生成汇总报告")
    report_path = os.path.join(results_dir, 'pb_analysis_report.txt')
    Visualizer.create_summary_report(
        element='Pb',
        band_info=band_info,
        sc_results=results,
        save_path=report_path
    )
    print()

    print("="*70)
    print("分析完成！")
    print(f"所有结果保存在: {results_dir}")
    print("="*70)


if __name__ == "__main__":
    main()
