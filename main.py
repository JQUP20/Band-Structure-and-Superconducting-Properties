#!/usr/bin/env python3
"""
超导材料能带结构与超导性质分析主程序

提供命令行界面进行DFT能带计算和超导临界温度预测
"""

import argparse
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.band_structure import BandStructureCalculator
from src.superconductor import SuperconductorAnalyzer
from src.visualization import Visualizer
from src.utils import ensure_dir


def calculate_band_structure(element, output_dir):
    """计算能带结构"""
    print(f"\n计算 {element} 的能带结构...")

    calc = BandStructureCalculator(element)
    calc.build_structure()
    calc.calculate_band_structure(num_bands=6)

    # 保存结果
    ensure_dir(output_dir)
    band_path = os.path.join(output_dir, f'{element}_band_structure.png')
    data_path = os.path.join(output_dir, f'{element}_band_data.txt')

    calc.plot_band_structure(save_path=band_path)
    calc.save_band_data(data_path)

    # 打印信息
    info = calc.get_band_info()
    print(f"\n能带信息:")
    print(f"  能带数: {info['num_bands']}")
    print(f"  费米面穿越: {info['num_fermi_crossings']} 条能带")
    print(f"  能带宽度: {info['bandwidth']:.3f} eV")

    return calc


def predict_tc(element, output_dir, method='mcmillan'):
    """预测超导临界温度"""
    print(f"\n预测 {element} 的超导临界温度...")

    analyzer = SuperconductorAnalyzer(element)

    # 计算能带和DOS
    analyzer.band_calc.calculate_band_structure(num_bands=6)
    analyzer.calculate_dos()

    # 分析超导性质
    results = analyzer.analyze_superconductivity(method=method)

    # 保存结果
    ensure_dir(output_dir)

    dos_path = os.path.join(output_dir, f'{element}_dos.png')
    tc_path = os.path.join(output_dir, f'{element}_tc_vs_lambda.png')
    combined_path = os.path.join(output_dir, f'{element}_combined.png')
    report_path = os.path.join(output_dir, f'{element}_report.txt')

    analyzer.plot_dos(save_path=dos_path)
    analyzer.plot_tc_vs_lambda(save_path=tc_path)

    Visualizer.plot_combined_analysis(
        analyzer.band_calc,
        analyzer,
        save_path=combined_path
    )

    band_info = analyzer.band_calc.get_band_info()
    Visualizer.create_summary_report(
        element=element,
        band_info=band_info,
        sc_results=results,
        save_path=report_path
    )

    return analyzer, results


def full_analysis(element, output_dir):
    """完整分析"""
    print(f"\n{'='*70}")
    print(f"完整分析: {element}")
    print(f"{'='*70}")

    # 计算能带
    calc = calculate_band_structure(element, output_dir)

    # 预测Tc
    analyzer, results = predict_tc(element, output_dir)

    # 额外可视化
    print(f"\n生成额外可视化...")
    fermi_path = os.path.join(output_dir, f'{element}_fermi_surface.png')
    phase_path = os.path.join(output_dir, f'{element}_phase_diagram.png')

    Visualizer.plot_fermi_surface_2d(
        analyzer.band_calc,
        save_path=fermi_path
    )

    Visualizer.plot_phase_diagram(save_path=phase_path)

    print(f"\n{'='*70}")
    print(f"分析完成！结果保存在: {output_dir}")
    print(f"{'='*70}\n")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='超导材料能带结构与超导性质分析',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 计算铅的能带结构
  python main.py -e Pb -m band

  # 预测铅的超导临界温度
  python main.py -e Pb -m tc

  # 完整分析
  python main.py -e Pb -m full

  # 使用Allen-Dynes公式
  python main.py -e Pb -m tc --method allen-dynes

支持的材料: Pb, Al
        """
    )

    parser.add_argument('-e', '--element',
                       type=str,
                       default='Pb',
                       help='元素符号 (默认: Pb)')

    parser.add_argument('-m', '--mode',
                       type=str,
                       choices=['band', 'tc', 'full'],
                       default='full',
                       help='运行模式 (默认: full)')

    parser.add_argument('-o', '--output',
                       type=str,
                       default='results',
                       help='输出目录 (默认: results)')

    parser.add_argument('--method',
                       type=str,
                       choices=['mcmillan', 'allen-dynes'],
                       default='mcmillan',
                       help='Tc预测方法 (默认: mcmillan)')

    args = parser.parse_args()

    # 检查元素是否支持
    supported_elements = ['Pb', 'Al']
    if args.element not in supported_elements:
        print(f"错误: 不支持的元素 '{args.element}'")
        print(f"支持的元素: {', '.join(supported_elements)}")
        sys.exit(1)

    # 创建输出目录
    output_dir = args.output
    ensure_dir(output_dir)

    print(f"\n{'='*70}")
    print(f"超导材料分析程序")
    print(f"{'='*70}")
    print(f"材料: {args.element}")
    print(f"模式: {args.mode}")
    print(f"输出目录: {output_dir}")
    print(f"{'='*70}")

    try:
        if args.mode == 'band':
            calculate_band_structure(args.element, output_dir)

        elif args.mode == 'tc':
            predict_tc(args.element, output_dir, method=args.method)

        elif args.mode == 'full':
            full_analysis(args.element, output_dir)

        print("\n✓ 程序执行成功！")

    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
