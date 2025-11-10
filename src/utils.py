"""
辅助工具函数模块
"""

import numpy as np
from typing import Tuple, List
import os


def ensure_dir(directory: str) -> None:
    """
    确保目录存在，不存在则创建

    Args:
        directory: 目录路径
    """
    if not os.path.exists(directory):
        os.makedirs(directory)
        print(f"创建目录: {directory}")


def eV_to_K(energy_eV: float) -> float:
    """
    将能量从eV转换为K

    Args:
        energy_eV: 能量（eV）

    Returns:
        温度（K）
    """
    kB = 8.617333262e-5  # eV/K
    return energy_eV / kB


def K_to_eV(temperature_K: float) -> float:
    """
    将温度从K转换为eV

    Args:
        temperature_K: 温度（K）

    Returns:
        能量（eV）
    """
    kB = 8.617333262e-5  # eV/K
    return temperature_K * kB


def gaussian_broadening(x: np.ndarray,
                       x0: float,
                       amplitude: float = 1.0,
                       sigma: float = 0.1) -> np.ndarray:
    """
    高斯展宽函数

    Args:
        x: 自变量数组
        x0: 中心位置
        amplitude: 振幅
        sigma: 标准差

    Returns:
        高斯函数值
    """
    return amplitude * np.exp(-(x - x0)**2 / (2 * sigma**2)) / (sigma * np.sqrt(2 * np.pi))


def lorentzian_broadening(x: np.ndarray,
                         x0: float,
                         amplitude: float = 1.0,
                         gamma: float = 0.1) -> np.ndarray:
    """
    洛伦兹展宽函数

    Args:
        x: 自变量数组
        x0: 中心位置
        amplitude: 振幅
        gamma: 半高全宽的一半

    Returns:
        洛伦兹函数值
    """
    return amplitude * (gamma / np.pi) / ((x - x0)**2 + gamma**2)


def fermi_dirac(energy: np.ndarray,
                mu: float = 0.0,
                temperature: float = 300) -> np.ndarray:
    """
    费米-狄拉克分布函数

    Args:
        energy: 能量数组（eV）
        mu: 化学势（eV）
        temperature: 温度（K）

    Returns:
        占据概率
    """
    kB = 8.617333262e-5  # eV/K
    kT = kB * temperature

    # 避免数值溢出
    x = (energy - mu) / kT
    x = np.clip(x, -100, 100)

    return 1.0 / (1.0 + np.exp(x))


def dos_integration(dos: np.ndarray,
                   energies: np.ndarray,
                   energy_range: Tuple[float, float]) -> float:
    """
    在指定能量范围内积分态密度

    Args:
        dos: 态密度数组
        energies: 能量数组
        energy_range: 能量范围 (E_min, E_max)

    Returns:
        积分值
    """
    mask = (energies >= energy_range[0]) & (energies <= energy_range[1])
    return np.trapz(dos[mask], energies[mask])


def calculate_debye_frequency(debye_temp: float) -> float:
    """
    从德拜温度计算德拜频率

    Args:
        debye_temp: 德拜温度（K）

    Returns:
        德拜频率（rad/s）
    """
    kB = 1.380649e-23  # J/K
    hbar = 1.054571817e-34  # J·s

    return kB * debye_temp / hbar


def calculate_penetration_depth(tc: float,
                                lambda_l0: float = 39e-9,
                                temperature: float = 0) -> float:
    """
    计算伦敦穿透深度（温度依赖）

    λ(T) = λ(0) / sqrt(1 - (T/Tc)⁴)

    Args:
        tc: 临界温度（K）
        lambda_l0: 零温穿透深度（m），铅约为39 nm
        temperature: 温度（K）

    Returns:
        穿透深度（m）
    """
    if temperature >= tc:
        return np.inf

    if temperature == 0:
        return lambda_l0

    return lambda_l0 / np.sqrt(1 - (temperature / tc)**4)


def calculate_coherence_length(tc: float,
                              xi_0: float = 83e-9) -> float:
    """
    计算相干长度（BCS理论）

    ξ₀ = 0.18 * ℏ * vF / (kB * Tc)

    Args:
        tc: 临界温度（K）
        xi_0: 零温相干长度（m），铅约为83 nm

    Returns:
        相干长度（m）
    """
    return xi_0


def bcs_gap_temperature(tc: float,
                       temperature: float) -> float:
    """
    BCS超导能隙的温度依赖（简化公式）

    Δ(T) ≈ Δ(0) * tanh(1.74 * sqrt(Tc/T - 1))

    Args:
        tc: 临界温度（K）
        temperature: 温度（K）

    Returns:
        能隙（相对于零温值）
    """
    if temperature >= tc:
        return 0.0

    if temperature == 0:
        return 1.0

    # BCS零温能隙
    # Δ(0) = 1.764 * kB * Tc

    ratio = tc / temperature - 1
    if ratio <= 0:
        return 0.0

    return np.tanh(1.74 * np.sqrt(ratio))


def critical_field_temperature(hc0: float,
                               tc: float,
                               temperature: float) -> float:
    """
    临界磁场的温度依赖

    Hc(T) = Hc(0) * [1 - (T/Tc)²]

    Args:
        hc0: 零温临界磁场（T）
        tc: 临界温度（K）
        temperature: 温度（K）

    Returns:
        临界磁场（T）
    """
    if temperature >= tc:
        return 0.0

    return hc0 * (1 - (temperature / tc)**2)


def format_scientific(value: float, precision: int = 3) -> str:
    """
    格式化科学计数法输出

    Args:
        value: 数值
        precision: 精度

    Returns:
        格式化字符串
    """
    if abs(value) < 1e-10:
        return "0"
    elif abs(value) < 0.01 or abs(value) > 1000:
        return f"{value:.{precision}e}"
    else:
        return f"{value:.{precision}f}"


def print_table(data: List[List[str]],
               headers: List[str] = None) -> None:
    """
    打印格式化表格

    Args:
        data: 表格数据（行列表）
        headers: 表头
    """
    if headers:
        data = [headers] + data

    # 计算列宽
    col_widths = [max(len(str(item)) for item in col) for col in zip(*data)]

    # 分隔线
    separator = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"

    print(separator)

    for i, row in enumerate(data):
        formatted_row = "| " + " | ".join(
            str(item).ljust(w) for item, w in zip(row, col_widths)
        ) + " |"
        print(formatted_row)

        if i == 0 and headers:
            print(separator)

    print(separator)


def load_experimental_data(element: str) -> dict:
    """
    加载实验数据

    Args:
        element: 元素符号

    Returns:
        实验数据字典
    """
    # 超导材料实验数据库
    database = {
        'Pb': {
            'tc': 7.2,
            'hc0': 0.0803,  # T
            'lambda_l': 39e-9,  # m
            'xi_0': 83e-9,  # m
            'lambda_ep': 1.55,
            'gamma': 3.0,  # mJ/(mol·K²)
        },
        'Al': {
            'tc': 1.18,
            'hc0': 0.0105,
            'lambda_l': 50e-9,
            'xi_0': 1600e-9,
            'lambda_ep': 0.43,
            'gamma': 1.35,
        },
        'Nb': {
            'tc': 9.25,
            'hc0': 0.206,
            'lambda_l': 39e-9,
            'xi_0': 38e-9,
            'lambda_ep': 1.04,
            'gamma': 7.79,
        },
        'Sn': {
            'tc': 3.72,
            'hc0': 0.0305,
            'lambda_l': 51e-9,
            'xi_0': 230e-9,
            'lambda_ep': 0.72,
            'gamma': 1.78,
        }
    }

    return database.get(element, {})


if __name__ == "__main__":
    # 测试函数
    print("辅助工具函数模块")

    # 测试单位转换
    print(f"\n1 eV = {eV_to_K(1):.2f} K")
    print(f"300 K = {K_to_eV(300):.6f} eV")

    # 测试费米-狄拉克分布
    energies = np.linspace(-1, 1, 100)
    fd_0K = fermi_dirac(energies, temperature=0.1)
    fd_300K = fermi_dirac(energies, temperature=300)

    print(f"\n费米-狄拉克分布计算完成")

    # 测试实验数据加载
    pb_data = load_experimental_data('Pb')
    print(f"\n铅的实验数据:")
    for key, value in pb_data.items():
        print(f"  {key}: {format_scientific(value)}")
