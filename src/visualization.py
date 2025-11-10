"""
可视化工具模块

提供各种可视化功能，包括能带、DOS、费米面等
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D
from typing import Optional, Tuple, List
import matplotlib.gridspec as gridspec


class Visualizer:
    """
    超导材料可视化工具
    """

    @staticmethod
    def plot_combined_analysis(band_calc,
                               sc_analyzer,
                               save_path: Optional[str] = None):
        """
        绘制综合分析图（能带+DOS组合）

        Args:
            band_calc: BandStructureCalculator实例
            sc_analyzer: SuperconductorAnalyzer实例
            save_path: 保存路径
        """
        # 确保数据已计算
        if band_calc.bands is None:
            band_calc.calculate_band_structure()
        if sc_analyzer.dos_energies is None:
            sc_analyzer.calculate_dos()

        # 创建图形
        fig = plt.figure(figsize=(16, 6))
        gs = gridspec.GridSpec(1, 2, width_ratios=[2, 1])

        # 左图：能带结构
        ax1 = plt.subplot(gs[0])

        # 计算k点距离
        nkpoints = len(band_calc.kpath)
        k_distance = np.zeros(nkpoints)
        for i in range(1, nkpoints):
            k_distance[i] = k_distance[i-1] + np.linalg.norm(
                band_calc.kpath[i] - band_calc.kpath[i-1])

        # 绘制能带
        for n in range(band_calc.bands.shape[1]):
            ax1.plot(k_distance, band_calc.bands[:, n], 'b-', linewidth=1.5)

        # 费米能级
        ax1.axhline(y=0, color='r', linestyle='--', linewidth=1.5, label='Fermi Level')

        # 高对称点
        for idx, label in zip(band_calc.kpath_special_indices, band_calc.kpath_labels):
            ax1.axvline(x=k_distance[idx], color='gray', linestyle='-', linewidth=0.5, alpha=0.5)

        special_k_distances = [k_distance[idx] for idx in band_calc.kpath_special_indices]
        display_labels = [r'$\Gamma$' if l == 'Gamma' else l for l in band_calc.kpath_labels]
        ax1.set_xticks(special_k_distances)
        ax1.set_xticklabels(display_labels)

        ax1.set_xlabel('Wave Vector', fontsize=12)
        ax1.set_ylabel('Energy (eV)', fontsize=12)
        ax1.set_title(f'Band Structure of {band_calc.element}', fontsize=13, fontweight='bold')
        ax1.set_ylim(-10, 10)
        ax1.grid(True, alpha=0.3)
        ax1.legend()

        # 右图：态密度
        ax2 = plt.subplot(gs[1])

        ax2.plot(sc_analyzer.dos_values, sc_analyzer.dos_energies, 'b-', linewidth=2)
        ax2.fill_betweenx(sc_analyzer.dos_energies, 0, sc_analyzer.dos_values, alpha=0.3)

        # 费米能级
        ax2.axhline(y=0, color='r', linestyle='--', linewidth=1.5, label='Fermi Level')

        # 标记费米能级处的DOS
        if sc_analyzer.fermi_dos is not None:
            ax2.plot(sc_analyzer.fermi_dos, 0, 'ro', markersize=8)
            ax2.text(sc_analyzer.fermi_dos * 1.1, 0.5,
                    f'N(EF)={sc_analyzer.fermi_dos:.3f}',
                    fontsize=9, rotation=0)

        ax2.set_ylabel('Energy (eV)', fontsize=12)
        ax2.set_xlabel('DOS (states/eV/cell)', fontsize=12)
        ax2.set_title(f'Density of States', fontsize=13, fontweight='bold')
        ax2.set_ylim(-10, 10)
        ax2.grid(True, alpha=0.3)
        ax2.legend()

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"综合分析图已保存至: {save_path}")

        plt.show()

    @staticmethod
    def plot_fermi_surface_2d(band_calc,
                              band_index: int = 0,
                              kz: float = 0.0,
                              resolution: int = 100,
                              save_path: Optional[str] = None):
        """
        绘制2D费米面截面

        Args:
            band_calc: BandStructureCalculator实例
            band_index: 能带索引
            kz: kz平面的值
            resolution: 分辨率
            save_path: 保存路径
        """
        # 创建kx-ky网格
        kx = np.linspace(-0.5, 0.5, resolution)
        ky = np.linspace(-0.5, 0.5, resolution)
        KX, KY = np.meshgrid(kx, ky)

        # 计算能量（简化模型）
        a = band_calc.params['lattice_constant']
        t = band_calc.params['hopping']

        # 紧束缚色散
        E = np.zeros_like(KX)
        for i in range(resolution):
            for j in range(resolution):
                kx_val = KX[i, j] * 2 * np.pi / a
                ky_val = KY[i, j] * 2 * np.pi / a
                kz_val = kz * 2 * np.pi / a

                cos_term = np.cos(kx_val) + np.cos(ky_val) + np.cos(kz_val)
                E[i, j] = 2 * t * cos_term + band_index * 1.5 - 2.0

        # 绘制等高线图
        fig, ax = plt.subplots(figsize=(8, 7))

        # 费米面（E=0）
        contour = ax.contour(KX, KY, E, levels=[0], colors='red', linewidths=2.5)
        ax.clabel(contour, inline=True, fontsize=10)

        # 能量等高线
        levels = np.linspace(-5, 5, 21)
        contourf = ax.contourf(KX, KY, E, levels=levels, cmap='RdBu_r', alpha=0.6)

        cbar = plt.colorbar(contourf, ax=ax)
        cbar.set_label('Energy (eV)', fontsize=11)

        ax.set_xlabel(r'$k_x$ (units of $2\pi/a$)', fontsize=12)
        ax.set_ylabel(r'$k_y$ (units of $2\pi/a$)', fontsize=12)
        ax.set_title(f'Fermi Surface Cross-section of {band_calc.element}\n'
                    f'(band {band_index}, kz = {kz})',
                    fontsize=13, fontweight='bold')
        ax.set_aspect('equal')
        ax.grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"费米面图已保存至: {save_path}")

        plt.show()

    @staticmethod
    def plot_comparison(elements: List[str],
                       results_list: List[dict],
                       save_path: Optional[str] = None):
        """
        比较多种材料的超导性质

        Args:
            elements: 元素列表
            results_list: 分析结果列表
            save_path: 保存路径
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))

        # 提取数据
        lambdas = [r['lambda'] for r in results_list]
        tc_pred = [r['tc_predicted'] for r in results_list]
        tc_exp = [r.get('tc_experimental') for r in results_list]
        fermi_dos = [r['fermi_dos'] for r in results_list]
        debye_temps = [r['debye_temp'] for r in results_list]

        x_pos = np.arange(len(elements))

        # 图1: 电声耦合常数
        axes[0, 0].bar(x_pos, lambdas, color='steelblue', alpha=0.7)
        axes[0, 0].set_xticks(x_pos)
        axes[0, 0].set_xticklabels(elements)
        axes[0, 0].set_ylabel(r'$\lambda$', fontsize=12)
        axes[0, 0].set_title('Electron-Phonon Coupling Constant', fontweight='bold')
        axes[0, 0].grid(True, alpha=0.3, axis='y')

        # 图2: 临界温度比较
        width = 0.35
        if all(tc is not None for tc in tc_exp):
            axes[0, 1].bar(x_pos - width/2, tc_pred, width, label='Predicted', color='coral', alpha=0.7)
            axes[0, 1].bar(x_pos + width/2, tc_exp, width, label='Experimental', color='lightgreen', alpha=0.7)
            axes[0, 1].legend()
        else:
            axes[0, 1].bar(x_pos, tc_pred, color='coral', alpha=0.7)

        axes[0, 1].set_xticks(x_pos)
        axes[0, 1].set_xticklabels(elements)
        axes[0, 1].set_ylabel('Tc (K)', fontsize=12)
        axes[0, 1].set_title('Critical Temperature', fontweight='bold')
        axes[0, 1].grid(True, alpha=0.3, axis='y')

        # 图3: 费米能级态密度
        axes[1, 0].bar(x_pos, fermi_dos, color='mediumpurple', alpha=0.7)
        axes[1, 0].set_xticks(x_pos)
        axes[1, 0].set_xticklabels(elements)
        axes[1, 0].set_ylabel('N(EF) (states/eV/cell)', fontsize=12)
        axes[1, 0].set_title('Density of States at Fermi Level', fontweight='bold')
        axes[1, 0].grid(True, alpha=0.3, axis='y')

        # 图4: 德拜温度
        axes[1, 1].bar(x_pos, debye_temps, color='orange', alpha=0.7)
        axes[1, 1].set_xticks(x_pos)
        axes[1, 1].set_xticklabels(elements)
        axes[1, 1].set_ylabel(r'$\theta_D$ (K)', fontsize=12)
        axes[1, 1].set_title('Debye Temperature', fontweight='bold')
        axes[1, 1].grid(True, alpha=0.3, axis='y')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"比较图已保存至: {save_path}")

        plt.show()

    @staticmethod
    def plot_phase_diagram(save_path: Optional[str] = None):
        """
        绘制超导相图（温度-磁场）

        Args:
            save_path: 保存路径
        """
        # 创建T-H相图（简化模型）
        fig, ax = plt.subplots(figsize=(8, 6))

        # 铅的参数
        tc = 7.2  # K
        hc0 = 0.08  # T (近似)

        # 温度范围
        T = np.linspace(0, tc, 100)

        # 临界磁场 Hc(T) = Hc(0) * [1 - (T/Tc)²]
        Hc = hc0 * (1 - (T/tc)**2)

        ax.plot(T, Hc, 'b-', linewidth=2.5)
        ax.fill_between(T, 0, Hc, alpha=0.3, color='lightblue', label='Superconducting')
        ax.fill_between(T, Hc, ax.get_ylim()[1], alpha=0.3, color='lightcoral', label='Normal')

        ax.set_xlabel('Temperature (K)', fontsize=12)
        ax.set_ylabel('Critical Magnetic Field Hc (T)', fontsize=12)
        ax.set_title('Superconducting Phase Diagram (Pb)', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=11)
        ax.set_xlim(0, tc)
        ax.set_ylim(0, hc0 * 1.1)

        # 标注关键点
        ax.plot(0, hc0, 'ro', markersize=8)
        ax.text(0.2, hc0, f'Hc(0) = {hc0:.3f} T', fontsize=10)
        ax.plot(tc, 0, 'ro', markersize=8)
        ax.text(tc * 0.7, 0.005, f'Tc = {tc:.1f} K', fontsize=10)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"相图已保存至: {save_path}")

        plt.show()

    @staticmethod
    def create_summary_report(element: str,
                             band_info: dict,
                             sc_results: dict,
                             save_path: Optional[str] = None):
        """
        创建文本汇总报告

        Args:
            element: 元素符号
            band_info: 能带信息字典
            sc_results: 超导分析结果字典
            save_path: 保存路径
        """
        report = []
        report.append("=" * 70)
        report.append(f"超导材料分析报告: {element}")
        report.append("=" * 70)
        report.append("")

        # 晶体结构信息
        report.append("## 晶体结构")
        report.append(f"  结构类型: {band_info['structure']}")
        report.append(f"  晶格常数: {band_info['lattice_constant']:.3f} Å")
        report.append("")

        # 能带结构信息
        report.append("## 能带结构")
        report.append(f"  计算能带数: {band_info['num_bands']}")
        report.append(f"  k点数量: {band_info['num_kpoints']}")
        report.append(f"  费米面穿越能带数: {band_info['num_fermi_crossings']}")
        report.append(f"  总带宽: {band_info['bandwidth']:.3f} eV")
        report.append(f"  能带范围: [{band_info['band_minimum']:.3f}, {band_info['band_maximum']:.3f}] eV")
        report.append("")

        # 电子结构
        report.append("## 电子结构")
        report.append(f"  费米能级态密度 N(EF): {sc_results['fermi_dos']:.4f} states/eV/cell")
        report.append("")

        # 超导性质
        report.append("## 超导性质")
        report.append(f"  电声耦合常数 λ: {sc_results['lambda']:.3f}")
        report.append(f"  库仑赝势 μ*: {sc_results['mu_star']:.3f}")
        report.append(f"  德拜温度 θD: {sc_results['debye_temp']} K")
        report.append("")

        # 临界温度
        report.append("## 超导临界温度")
        report.append(f"  预测方法: {sc_results['prediction_method']}")
        report.append(f"  预测值 Tc: {sc_results['tc_predicted']:.2f} K")

        if sc_results['tc_experimental'] is not None:
            report.append(f"  实验值 Tc: {sc_results['tc_experimental']:.2f} K")
            if 'relative_error' in sc_results:
                report.append(f"  相对误差: {sc_results['relative_error']:.1f}%")
        report.append("")

        # BCS理论参数
        if sc_results['tc_experimental'] is not None:
            tc = sc_results['tc_experimental']
            # 能隙 Δ(0) = 1.764 * kB * Tc
            delta_0 = 1.764 * 8.617333262e-5 * tc * 1000  # meV
            report.append("## BCS理论参数")
            report.append(f"  零温能隙 Δ(0): {delta_0:.3f} meV")
            report.append(f"  2Δ(0)/kBTc: {2*delta_0/(8.617333262e-5*tc*1000):.3f} (理论值≈3.53)")
            report.append("")

        report.append("=" * 70)

        # 打印报告
        report_text = "\n".join(report)
        print(report_text)

        # 保存报告
        if save_path:
            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(report_text)
            print(f"\n报告已保存至: {save_path}")

        return report_text


if __name__ == "__main__":
    print("可视化工具模块")
    print("请通过主程序或示例脚本使用此模块")
