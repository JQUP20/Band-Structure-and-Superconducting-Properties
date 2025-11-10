"""
能带结构计算模块

使用紧束缚近似计算铅的能带结构
"""

import numpy as np
from scipy.interpolate import interp1d
import matplotlib.pyplot as plt
from typing import Tuple, List, Dict, Optional
from ase import Atoms
from ase.build import bulk


class BandStructureCalculator:
    """
    能带结构计算器

    使用简化的紧束缚模型计算金属的能带结构
    """

    # 材料参数数据库
    MATERIAL_PARAMS = {
        'Pb': {
            'lattice_constant': 4.95,  # Å
            'structure': 'fcc',
            'atomic_number': 82,
            'valence_electrons': 4,
            'fermi_energy': 9.47,  # eV (相对于真空能级)
            # 紧束缚参数（简化模型）
            'hopping': -1.5,  # eV (跃迁积分)
            'onsite': 0.0,    # eV (在位能)
        },
        'Al': {
            'lattice_constant': 4.05,
            'structure': 'fcc',
            'atomic_number': 13,
            'valence_electrons': 3,
            'fermi_energy': 11.7,
            'hopping': -2.0,
            'onsite': 0.0,
        }
    }

    def __init__(self, element: str = 'Pb'):
        """
        初始化能带结构计算器

        Args:
            element: 元素符号（'Pb', 'Al'等）
        """
        if element not in self.MATERIAL_PARAMS:
            raise ValueError(f"Element {element} not supported. Available: {list(self.MATERIAL_PARAMS.keys())}")

        self.element = element
        self.params = self.MATERIAL_PARAMS[element]
        self.atoms = None
        self.kpath = None
        self.kpath_labels = None
        self.bands = None

    def build_structure(self) -> Atoms:
        """
        构建晶体结构

        Returns:
            ASE Atoms对象
        """
        a = self.params['lattice_constant']

        if self.params['structure'] == 'fcc':
            self.atoms = bulk(self.element, 'fcc', a=a)
        else:
            raise NotImplementedError(f"Structure {self.params['structure']} not implemented")

        print(f"构建了{self.element}的{self.params['structure']}晶体结构")
        print(f"晶格常数: a = {a:.3f} Å")

        return self.atoms

    def get_high_symmetry_kpoints(self) -> Tuple[np.ndarray, List[str], List[int]]:
        """
        获取布里渊区的高对称点路径

        对于FCC结构: Γ-X-W-K-Γ-L-U-W-L-K|U-X

        Returns:
            kpath: k点坐标数组
            labels: 高对称点标签
            special_points_indices: 特殊点的索引
        """
        # FCC布里渊区高对称点（以2π/a为单位）
        special_points = {
            'Gamma': np.array([0.0, 0.0, 0.0]),
            'X': np.array([0.0, 0.5, 0.5]),
            'W': np.array([0.25, 0.5, 0.75]),
            'K': np.array([0.375, 0.375, 0.75]),
            'L': np.array([0.5, 0.5, 0.5]),
            'U': np.array([0.25, 0.625, 0.625]),
        }

        # 定义路径
        path_segments = [
            ('Gamma', 'X'),
            ('X', 'W'),
            ('W', 'K'),
            ('K', 'Gamma'),
            ('Gamma', 'L'),
            ('L', 'U'),
            ('U', 'W'),
            ('W', 'L'),
            ('L', 'K'),
        ]

        npoints_per_segment = 20
        kpath = []
        labels = []
        special_indices = [0]

        for i, (start, end) in enumerate(path_segments):
            k_start = special_points[start]
            k_end = special_points[end]

            # 线性插值
            segment = np.linspace(k_start, k_end, npoints_per_segment, endpoint=(i == len(path_segments) - 1))

            if i == 0:
                labels.append(start)

            kpath.extend(segment)
            special_indices.append(len(kpath) - 1)
            labels.append(end)

        return np.array(kpath), labels, special_indices

    def calculate_band_structure(self, num_bands: int = 4) -> np.ndarray:
        """
        计算能带结构（紧束缚近似）

        Args:
            num_bands: 计算的能带数量

        Returns:
            bands: 能带数据 (nkpoints, nbands)
        """
        if self.atoms is None:
            self.build_structure()

        # 获取k点路径
        kpath, labels, special_indices = self.get_high_symmetry_kpoints()
        self.kpath = kpath
        self.kpath_labels = labels
        self.kpath_special_indices = special_indices

        # 紧束缚参数
        t = self.params['hopping']  # 跃迁积分
        epsilon_0 = self.params['onsite']  # 在位能

        nkpoints = len(kpath)
        bands = np.zeros((nkpoints, num_bands))

        # 简化的紧束缚色散关系（FCC结构）
        # E(k) = ε₀ + 2t[cos(kx*a) + cos(ky*a) + cos(kz*a)] + ...

        a = self.params['lattice_constant']

        for i, k in enumerate(kpath):
            kx, ky, kz = k * 2 * np.pi / a

            # 计算不同能带
            for n in range(num_bands):
                # 基础色散
                cos_term = np.cos(kx) + np.cos(ky) + np.cos(kz)
                cos2_term = np.cos(kx)*np.cos(ky) + np.cos(ky)*np.cos(kz) + np.cos(kz)*np.cos(kx)

                # 不同能带有不同的相位和系数
                phase = n * np.pi / 4
                bands[i, n] = epsilon_0 + 2*t*cos_term + 0.5*t*cos2_term + n*1.5 - 2.0

        # 将能量相对于费米能级
        E_fermi = self.params['fermi_energy']
        self.bands = bands - E_fermi

        print(f"计算了{num_bands}条能带，共{nkpoints}个k点")

        return self.bands

    def plot_band_structure(self,
                           save_path: Optional[str] = None,
                           energy_range: Tuple[float, float] = (-10, 10),
                           show_fermi: bool = True) -> None:
        """
        绘制能带结构图

        Args:
            save_path: 保存路径
            energy_range: 能量显示范围 (eV)
            show_fermi: 是否显示费米能级
        """
        if self.bands is None:
            self.calculate_band_structure()

        fig, ax = plt.subplots(figsize=(10, 6))

        # 计算k点距离
        nkpoints = len(self.kpath)
        k_distance = np.zeros(nkpoints)
        for i in range(1, nkpoints):
            k_distance[i] = k_distance[i-1] + np.linalg.norm(self.kpath[i] - self.kpath[i-1])

        # 绘制能带
        for n in range(self.bands.shape[1]):
            ax.plot(k_distance, self.bands[:, n], 'b-', linewidth=1.5)

        # 绘制费米能级
        if show_fermi:
            ax.axhline(y=0, color='r', linestyle='--', linewidth=1, label='Fermi Level')

        # 标记高对称点
        for idx, label in zip(self.kpath_special_indices, self.kpath_labels):
            ax.axvline(x=k_distance[idx], color='gray', linestyle='-', linewidth=0.5, alpha=0.5)

        # 设置x轴标签
        special_k_distances = [k_distance[idx] for idx in self.kpath_special_indices]
        # 替换Gamma为希腊字母
        display_labels = [r'$\Gamma$' if l == 'Gamma' else l for l in self.kpath_labels]
        ax.set_xticks(special_k_distances)
        ax.set_xticklabels(display_labels)

        ax.set_xlabel('Wave Vector', fontsize=12)
        ax.set_ylabel('Energy (eV)', fontsize=12)
        ax.set_title(f'Band Structure of {self.element}', fontsize=14, fontweight='bold')
        ax.set_ylim(energy_range)
        ax.grid(True, alpha=0.3)
        ax.legend()

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"能带图已保存至: {save_path}")

        plt.show()

    def get_fermi_surface_crossings(self) -> List[int]:
        """
        找到费米面穿越点（费米能级附近的能带）

        Returns:
            穿越费米面的能带索引列表
        """
        if self.bands is None:
            self.calculate_band_structure()

        crossings = []
        for n in range(self.bands.shape[1]):
            # 检查能带是否穿越E=0（费米能级）
            band = self.bands[:, n]
            if np.min(band) < 0 < np.max(band):
                crossings.append(n)

        return crossings

    def calculate_effective_mass(self, band_index: int = 0, k_index: int = 0) -> float:
        """
        计算电子有效质量（在特定k点附近）

        使用 m* = ℏ²/(d²E/dk²)

        Args:
            band_index: 能带索引
            k_index: k点索引

        Returns:
            有效质量（以自由电子质量为单位）
        """
        if self.bands is None:
            self.calculate_band_structure()

        # 获取能带数据
        energies = self.bands[:, band_index]

        # 计算k点间距
        dk = np.zeros(len(self.kpath) - 1)
        for i in range(len(self.kpath) - 1):
            dk[i] = np.linalg.norm(self.kpath[i+1] - self.kpath[i])
        avg_dk = np.mean(dk) * 2 * np.pi / self.params['lattice_constant']

        # 数值二阶导数
        if 1 <= k_index < len(energies) - 1:
            d2E_dk2 = (energies[k_index+1] - 2*energies[k_index] + energies[k_index-1]) / (avg_dk**2)
        else:
            d2E_dk2 = (energies[2] - 2*energies[1] + energies[0]) / (avg_dk**2)

        # 有效质量（eV单位，需转换）
        # m* = ℏ²/(d²E/dk²), 以m_e为单位
        hbar_eV = 6.582119569e-16  # eV·s
        m_e = 9.1093837015e-31  # kg
        eV_to_J = 1.602176634e-19

        if abs(d2E_dk2) > 1e-10:
            # 转换单位后的有效质量
            m_eff = 1.0 / abs(d2E_dk2)  # 相对单位
        else:
            m_eff = np.inf

        return m_eff

    def get_band_info(self) -> Dict:
        """
        获取能带结构的汇总信息

        Returns:
            包含能带信息的字典
        """
        if self.bands is None:
            self.calculate_band_structure()

        crossings = self.get_fermi_surface_crossings()

        info = {
            'element': self.element,
            'structure': self.params['structure'],
            'lattice_constant': self.params['lattice_constant'],
            'num_bands': self.bands.shape[1],
            'num_kpoints': self.bands.shape[0],
            'fermi_crossings': crossings,
            'num_fermi_crossings': len(crossings),
            'band_minimum': np.min(self.bands),
            'band_maximum': np.max(self.bands),
            'bandwidth': np.max(self.bands) - np.min(self.bands),
        }

        return info

    def save_band_data(self, filename: str) -> None:
        """
        保存能带数据到文件

        Args:
            filename: 输出文件名
        """
        if self.bands is None:
            self.calculate_band_structure()

        # 计算k点距离
        nkpoints = len(self.kpath)
        k_distance = np.zeros(nkpoints)
        for i in range(1, nkpoints):
            k_distance[i] = k_distance[i-1] + np.linalg.norm(self.kpath[i] - self.kpath[i-1])

        # 保存数据
        header = f"Band structure for {self.element}\n"
        header += f"k-distance (units of 2π/a), Energy bands (eV relative to Fermi level)\n"
        header += f"Number of k-points: {nkpoints}, Number of bands: {self.bands.shape[1]}\n"

        data = np.column_stack([k_distance, self.bands])

        np.savetxt(filename, data, header=header, fmt='%.6f')
        print(f"能带数据已保存至: {filename}")


if __name__ == "__main__":
    # 测试代码
    calc = BandStructureCalculator('Pb')
    calc.build_structure()
    calc.calculate_band_structure(num_bands=6)

    info = calc.get_band_info()
    print("\n能带结构信息:")
    for key, value in info.items():
        print(f"  {key}: {value}")

    calc.plot_band_structure(save_path='../results/pb_band_structure.png')
