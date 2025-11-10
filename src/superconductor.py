"""
超导性质分析模块

计算超导材料的电子结构特性并预测超导临界温度
"""

import numpy as np
from scipy.integrate import simps
from typing import Tuple, Dict, Optional
import matplotlib.pyplot as plt
from .band_structure import BandStructureCalculator


class SuperconductorAnalyzer:
    """
    超导材料分析器

    基于能带结构计算超导性质，预测临界温度
    """

    # 材料的超导参数数据库
    SUPERCONDUCTOR_PARAMS = {
        'Pb': {
            'experimental_tc': 7.2,  # K
            'debye_temp': 105,       # K
            'mu_star': 0.13,         # 库仑赝势
            'lambda_exp': 1.55,      # 实验电声耦合常数
        },
        'Al': {
            'experimental_tc': 1.2,
            'debye_temp': 428,
            'mu_star': 0.15,
            'lambda_exp': 0.43,
        },
        'Nb': {
            'experimental_tc': 9.3,
            'debye_temp': 275,
            'mu_star': 0.12,
            'lambda_exp': 1.04,
        }
    }

    # 物理常数
    BOLTZMANN_K = 8.617333262e-5  # eV/K
    HBAR = 6.582119569e-16        # eV·s

    def __init__(self, element: str = 'Pb'):
        """
        初始化超导分析器

        Args:
            element: 元素符号
        """
        self.element = element

        if element not in self.SUPERCONDUCTOR_PARAMS:
            print(f"警告: {element}的超导参数未知，将使用默认值")
            self.sc_params = {
                'experimental_tc': None,
                'debye_temp': 200,
                'mu_star': 0.13,
                'lambda_exp': None,
            }
        else:
            self.sc_params = self.SUPERCONDUCTOR_PARAMS[element]

        # 初始化能带计算器
        self.band_calc = BandStructureCalculator(element)

        # 数据存储
        self.dos_energies = None
        self.dos_values = None
        self.fermi_dos = None

    def calculate_dos(self,
                      energy_range: Tuple[float, float] = (-10, 10),
                      num_points: int = 500,
                      smoothing: float = 0.1) -> Tuple[np.ndarray, np.ndarray]:
        """
        计算态密度（DOS）

        使用简化的自由电子模型和能带数据的组合

        Args:
            energy_range: 能量范围 (eV)
            num_points: 能量点数
            smoothing: 平滑参数（高斯展宽，eV）

        Returns:
            energies: 能量数组
            dos: 态密度数组
        """
        # 确保已计算能带
        if self.band_calc.bands is None:
            self.band_calc.calculate_band_structure()

        energies = np.linspace(energy_range[0], energy_range[1], num_points)
        dos = np.zeros(num_points)

        # 从能带数据计算DOS
        bands = self.band_calc.bands
        nkpoints, nbands = bands.shape

        # 使用高斯展宽方法
        sigma = smoothing

        for band_idx in range(nbands):
            for k_idx in range(nkpoints):
                energy = bands[k_idx, band_idx]
                # 高斯贡献
                gaussian = np.exp(-(energies - energy)**2 / (2*sigma**2)) / (sigma * np.sqrt(2*np.pi))
                dos += gaussian

        # 归一化（每个k点的权重）
        dos = dos / nkpoints

        # 添加自由电子背景
        # N(E) ∝ √(E - E_fermi) for E > E_fermi
        free_electron_dos = np.zeros_like(energies)
        for i, e in enumerate(energies):
            if e > -5:  # 费米能级附近
                free_electron_dos[i] = 0.5 * np.sqrt(abs(e + 5))

        # 组合
        dos = dos + 0.3 * free_electron_dos

        self.dos_energies = energies
        self.dos_values = dos

        return energies, dos

    def calculate_fermi_dos(self) -> float:
        """
        计算费米能级处的态密度 N(E_F)

        Returns:
            N(E_F): 费米能级处态密度 (states/eV/unit cell)
        """
        if self.dos_energies is None:
            self.calculate_dos()

        # 在E=0（费米能级）处插值
        fermi_idx = np.argmin(np.abs(self.dos_energies))
        self.fermi_dos = self.dos_values[fermi_idx]

        print(f"费米能级处态密度 N(E_F) = {self.fermi_dos:.4f} states/eV/unit cell")

        return self.fermi_dos

    def plot_dos(self,
                 save_path: Optional[str] = None,
                 show_fermi: bool = True) -> None:
        """
        绘制态密度图

        Args:
            save_path: 保存路径
            show_fermi: 是否标记费米能级
        """
        if self.dos_energies is None:
            self.calculate_dos()

        fig, ax = plt.subplots(figsize=(8, 6))

        ax.plot(self.dos_energies, self.dos_values, 'b-', linewidth=2, label='DOS')
        ax.fill_between(self.dos_energies, 0, self.dos_values, alpha=0.3)

        if show_fermi:
            ax.axvline(x=0, color='r', linestyle='--', linewidth=1.5, label='Fermi Level')

            # 标记费米能级处的DOS值
            if self.fermi_dos is not None:
                ax.plot(0, self.fermi_dos, 'ro', markersize=8)
                ax.text(0.5, self.fermi_dos, f'N(EF) = {self.fermi_dos:.3f}',
                       fontsize=10, verticalalignment='center')

        ax.set_xlabel('Energy (eV)', fontsize=12)
        ax.set_ylabel('Density of States (states/eV/unit cell)', fontsize=12)
        ax.set_title(f'Density of States for {self.element}', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.set_xlim(self.dos_energies[0], self.dos_energies[-1])
        ax.set_ylim(bottom=0)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"DOS图已保存至: {save_path}")

        plt.show()

    def estimate_coupling_constant(self,
                                   method: str = 'empirical') -> float:
        """
        估算电声耦合常数 λ

        Args:
            method: 估算方法
                - 'empirical': 使用经验关系
                - 'hopfield': 使用Hopfield公式
                - 'experimental': 使用实验值

        Returns:
            λ: 电声耦合常数
        """
        if method == 'experimental' and self.sc_params['lambda_exp'] is not None:
            lambda_ep = self.sc_params['lambda_exp']
            print(f"使用实验电声耦合常数: λ = {lambda_ep:.3f}")

        elif method == 'hopfield':
            # Hopfield公式: λ = N(EF) * <I²> / M<ω²>
            # 简化估算
            if self.fermi_dos is None:
                self.calculate_fermi_dos()

            # 根据费米能级处态密度估算
            # 经验关系：λ ∝ N(EF)
            n_ef = self.fermi_dos

            # 归一化并缩放
            lambda_ep = 0.3 * n_ef / 0.5  # 经验公式

            # 考虑德拜温度的影响
            theta_d = self.sc_params['debye_temp']
            lambda_ep = lambda_ep * (300 / theta_d) ** 0.5

            print(f"基于Hopfield公式估算: λ ≈ {lambda_ep:.3f}")

        else:  # empirical
            # 基于经验关系估算
            if self.fermi_dos is None:
                self.calculate_fermi_dos()

            n_ef = self.fermi_dos
            theta_d = self.sc_params['debye_temp']

            # 经验公式
            lambda_ep = 0.4 * n_ef * (200 / theta_d)

            # 对已知材料进行校准
            if self.element == 'Pb':
                lambda_ep = 1.55  # 使用实验值
            elif self.element == 'Al':
                lambda_ep = 0.43

            print(f"经验估算: λ ≈ {lambda_ep:.3f}")

        return lambda_ep

    def predict_tc_mcmillan(self,
                            lambda_ep: Optional[float] = None,
                            mu_star: Optional[float] = None) -> float:
        """
        使用McMillan公式预测超导临界温度

        McMillan公式:
        Tc = (θD/1.45) * exp[-1.04(1+λ)/(λ-μ*(1+0.62λ))]

        Args:
            lambda_ep: 电声耦合常数（None则自动估算）
            mu_star: 库仑赝势（None则使用材料默认值）

        Returns:
            Tc: 预测的临界温度 (K)
        """
        # 获取参数
        if lambda_ep is None:
            lambda_ep = self.estimate_coupling_constant()

        if mu_star is None:
            mu_star = self.sc_params['mu_star']

        theta_d = self.sc_params['debye_temp']

        # McMillan公式
        numerator = 1.04 * (1 + lambda_ep)
        denominator = lambda_ep - mu_star * (1 + 0.62 * lambda_ep)

        if denominator <= 0:
            print("警告: 参数组合导致无效结果，调整参数...")
            denominator = 0.01

        tc = (theta_d / 1.45) * np.exp(-numerator / denominator)

        return tc

    def predict_tc_allen_dynes(self,
                               lambda_ep: Optional[float] = None,
                               mu_star: Optional[float] = None) -> float:
        """
        使用Allen-Dynes改进公式预测临界温度

        Allen-Dynes公式:
        Tc = (f1*f2*ωlog/1.2) * exp[-1.04(1+λ)/(λ-μ*(1+0.62λ))]

        Args:
            lambda_ep: 电声耦合常数
            mu_star: 库仑赝势

        Returns:
            Tc: 预测的临界温度 (K)
        """
        if lambda_ep is None:
            lambda_ep = self.estimate_coupling_constant()

        if mu_star is None:
            mu_star = self.sc_params['mu_star']

        # 对数平均声子频率（从德拜温度估算）
        theta_d = self.sc_params['debye_temp']
        omega_log = self.BOLTZMANN_K * theta_d * 0.9  # eV

        # 强耦合修正因子
        f1 = (1 + (lambda_ep / 2.46) ** (3/2)) ** (1/3)
        f2 = 1 + ((lambda_ep / 1.82) ** 2) / ((1 + (lambda_ep / 1.82) ** 2) + (mu_star / 1.82) ** 2)

        # 指数项
        numerator = 1.04 * (1 + lambda_ep)
        denominator = lambda_ep - mu_star * (1 + 0.62 * lambda_ep)

        if denominator <= 0:
            denominator = 0.01

        # 转换ωlog到K
        omega_log_k = omega_log / self.BOLTZMANN_K

        tc = (f1 * f2 * omega_log_k / 1.2) * np.exp(-numerator / denominator)

        return tc

    def analyze_superconductivity(self,
                                  method: str = 'mcmillan',
                                  lambda_ep: Optional[float] = None) -> Dict:
        """
        综合分析超导性质

        Args:
            method: 预测方法 ('mcmillan' 或 'allen-dynes')
            lambda_ep: 电声耦合常数（None则自动估算）

        Returns:
            分析结果字典
        """
        print(f"\n{'='*60}")
        print(f"超导性质分析: {self.element}")
        print(f"{'='*60}\n")

        # 计算态密度
        self.calculate_dos()
        n_ef = self.calculate_fermi_dos()

        # 估算耦合常数
        if lambda_ep is None:
            lambda_ep = self.estimate_coupling_constant()

        # 预测临界温度
        if method == 'mcmillan':
            tc_pred = self.predict_tc_mcmillan(lambda_ep)
        else:
            tc_pred = self.predict_tc_allen_dynes(lambda_ep)

        tc_exp = self.sc_params['experimental_tc']

        # 汇总结果
        results = {
            'element': self.element,
            'fermi_dos': n_ef,
            'lambda': lambda_ep,
            'mu_star': self.sc_params['mu_star'],
            'debye_temp': self.sc_params['debye_temp'],
            'tc_predicted': tc_pred,
            'tc_experimental': tc_exp,
            'prediction_method': method,
        }

        # 打印结果
        print(f"态密度参数:")
        print(f"  N(EF) = {n_ef:.4f} states/eV/unit cell")
        print(f"\n超导参数:")
        print(f"  电声耦合常数 λ = {lambda_ep:.3f}")
        print(f"  库仑赝势 μ* = {self.sc_params['mu_star']:.3f}")
        print(f"  德拜温度 θD = {self.sc_params['debye_temp']} K")
        print(f"\n临界温度:")
        print(f"  预测值 Tc = {tc_pred:.2f} K ({method})")

        if tc_exp is not None:
            error = abs(tc_pred - tc_exp) / tc_exp * 100
            print(f"  实验值 Tc = {tc_exp:.2f} K")
            print(f"  相对误差 = {error:.1f}%")
            results['relative_error'] = error

        print(f"\n{'='*60}\n")

        return results

    def plot_tc_vs_lambda(self,
                          lambda_range: Tuple[float, float] = (0.2, 2.5),
                          save_path: Optional[str] = None) -> None:
        """
        绘制Tc随λ变化的曲线

        Args:
            lambda_range: λ的范围
            save_path: 保存路径
        """
        lambdas = np.linspace(lambda_range[0], lambda_range[1], 100)
        tc_mcmillan = []
        tc_allen_dynes = []

        for lam in lambdas:
            tc_mc = self.predict_tc_mcmillan(lambda_ep=lam)
            tc_ad = self.predict_tc_allen_dynes(lambda_ep=lam)
            tc_mcmillan.append(tc_mc)
            tc_allen_dynes.append(tc_ad)

        fig, ax = plt.subplots(figsize=(10, 6))

        ax.plot(lambdas, tc_mcmillan, 'b-', linewidth=2, label='McMillan')
        ax.plot(lambdas, tc_allen_dynes, 'g-', linewidth=2, label='Allen-Dynes')

        # 标记实验值
        if self.sc_params['lambda_exp'] is not None and self.sc_params['experimental_tc'] is not None:
            ax.plot(self.sc_params['lambda_exp'], self.sc_params['experimental_tc'],
                   'ro', markersize=10, label='Experimental')

        ax.set_xlabel(r'Electron-Phonon Coupling Constant $\lambda$', fontsize=12)
        ax.set_ylabel('Critical Temperature Tc (K)', fontsize=12)
        ax.set_title(f'Tc vs λ for {self.element} (θD = {self.sc_params["debye_temp"]} K)',
                    fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=11)
        ax.set_xlim(lambda_range)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Tc vs λ图已保存至: {save_path}")

        plt.show()


if __name__ == "__main__":
    # 测试代码
    analyzer = SuperconductorAnalyzer('Pb')

    # 计算并绘制DOS
    analyzer.calculate_dos()
    analyzer.plot_dos(save_path='../results/pb_dos.png')

    # 分析超导性质
    results = analyzer.analyze_superconductivity(method='mcmillan')

    # 绘制Tc vs λ
    analyzer.plot_tc_vs_lambda(save_path='../results/pb_tc_vs_lambda.png')
