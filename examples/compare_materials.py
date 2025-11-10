#!/usr/bin/env python3
"""
多种超导材料对比分析示例

比较Pb, Al, Nb等超导材料的性质
"""

import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.superconductor import SuperconductorAnalyzer
from src.visualization import Visualizer
from src.utils import ensure_dir, print_table


def analyze_material(element: str, verbose: bool = False):
    """
    分析单个材料

    Args:
        element: 元素符号
        verbose: 是否输出详细信息

    Returns:
        分析结果字典
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"分析材料: {element}")
        print(f"{'='*60}")

    analyzer = SuperconductorAnalyzer(element)

    # 计算能带和DOS
    analyzer.band_calc.calculate_band_structure(num_bands=6)
    analyzer.calculate_dos()
    analyzer.calculate_fermi_dos()

    # 分析超导性质
    results = analyzer.analyze_superconductivity(method='mcmillan')

    if verbose:
        print(f"{'='*60}\n")

    return results


def main():
    """主函数"""
    print("="*70)
    print("多种超导材料对比分析")
    print("="*70)
    print()

    # 确保结果目录存在
    results_dir = os.path.join(os.path.dirname(__file__), '..', 'results')
    ensure_dir(results_dir)

    # 要比较的材料
    elements = ['Pb', 'Al']  # Nb需要额外实现

    print(f"将比较以下材料: {', '.join(elements)}")
    print()

    # 分析所有材料
    results_list = []

    for element in elements:
        print(f"正在分析 {element}...")
        results = analyze_material(element, verbose=False)
        results_list.append(results)
        print(f"  ✓ {element} 分析完成")

    print()

    # 创建比较表格
    print("="*70)
    print("材料性质对比")
    print("="*70)
    print()

    # 准备表格数据
    table_data = []

    for element, results in zip(elements, results_list):
        row = [
            element,
            f"{results['lambda']:.3f}",
            f"{results['mu_star']:.3f}",
            f"{results['debye_temp']} K",
            f"{results['fermi_dos']:.4f}",
            f"{results['tc_predicted']:.2f} K",
        ]

        if results['tc_experimental'] is not None:
            row.append(f"{results['tc_experimental']:.2f} K")
            row.append(f"{results.get('relative_error', 0):.1f}%")
        else:
            row.append("N/A")
            row.append("N/A")

        table_data.append(row)

    headers = [
        "材料",
        "λ",
        "μ*",
        "θD",
        "N(EF)",
        "Tc (预测)",
        "Tc (实验)",
        "误差"
    ]

    print_table(table_data, headers)
    print()

    # 绘制对比图
    print("生成对比可视化图...")
    comparison_path = os.path.join(results_dir, 'materials_comparison.png')
    Visualizer.plot_comparison(
        elements=elements,
        results_list=results_list,
        save_path=comparison_path
    )
    print()

    # 分析趋势
    print("="*70)
    print("分析结论")
    print("="*70)
    print()

    # 按Tc排序
    sorted_materials = sorted(zip(elements, results_list),
                            key=lambda x: x[1]['tc_predicted'],
                            reverse=True)

    print("1. 临界温度排序（由高到低）:")
    for i, (elem, res) in enumerate(sorted_materials, 1):
        tc_pred = res['tc_predicted']
        tc_exp = res.get('tc_experimental', 'N/A')
        print(f"   {i}. {elem}: Tc = {tc_pred:.2f} K (实验: {tc_exp} K)")
    print()

    print("2. 电声耦合强度分类:")
    for elem, res in zip(elements, results_list):
        lambda_val = res['lambda']
        if lambda_val < 0.5:
            category = "弱耦合"
        elif lambda_val < 1.0:
            category = "中等耦合"
        else:
            category = "强耦合"
        print(f"   {elem}: λ = {lambda_val:.3f} ({category})")
    print()

    print("3. 关键观察:")
    print("   - 电声耦合常数λ越大，Tc通常越高")
    print("   - 德拜温度θD影响声子频率，进而影响Tc")
    print("   - 费米能级处态密度N(EF)反映电子对超导的贡献")
    print("   - McMillan公式对弱-中等耦合超导体预测较准确")
    print()

    print("="*70)
    print("对比分析完成！")
    print(f"结果保存在: {results_dir}")
    print("="*70)


if __name__ == "__main__":
    main()
