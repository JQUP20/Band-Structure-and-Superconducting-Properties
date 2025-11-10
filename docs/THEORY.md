# 理论背景

## 1. 密度泛函理论（DFT）

### 1.1 基本原理

密度泛函理论是一种量子力学方法，用于研究多电子体系的电子结构。其核心思想是将复杂的多体问题转化为单电子问题，通过电子密度 ρ(r) 而非波函数来描述体系。

### 1.2 Kohn-Sham方程

```
[-ℏ²/2m ∇² + V_eff(r)] ψ_i(r) = ε_i ψ_i(r)
```

其中有效势为：
```
V_eff(r) = V_ext(r) + V_H(r) + V_xc(r)
```

- V_ext: 外势（原子核势）
- V_H: Hartree势（电子间库仑作用）
- V_xc: 交换关联势

### 1.3 交换关联泛函

本项目使用PBE（Perdew-Burke-Ernzerhof）泛函，这是一种广义梯度近似（GGA）泛函，对金属体系描述准确。

## 2. 能带结构理论

### 2.1 布洛赫定理

在周期性势场中，电子波函数具有形式：
```
ψ_nk(r) = u_nk(r) e^(ik·r)
```

其中 u_nk(r) 具有晶格周期性。

### 2.2 布里渊区

倒格子空间中的第一布里渊区包含了所有独立的k点信息。对于FCC结构：

高对称点：
- Γ (0, 0, 0): 布里渊区中心
- X (0, 1/2, 1/2): 立方面心
- L (1/2, 1/2, 1/2): 立方顶点
- W (1/4, 1/2, 3/4): 六边形面心
- K (3/8, 3/8, 3/4): 六边形边中点

### 2.3 态密度（DOS）

态密度定义为：
```
N(E) = Σ_n ∫[BZ] δ(E - E_n(k)) dk
```

费米能级处的态密度 N(E_F) 对超导性质至关重要。

## 3. 超导理论

### 3.1 BCS理论基础

Bardeen-Cooper-Schrieffer（BCS）理论是常规超导体的微观理论：

1. **库珀对**: 费米面附近的电子通过交换声子形成束缚对
2. **能隙**: 超导态在费米能级处打开能隙 Δ
3. **临界温度**: 库珀对在 T > T_c 时解离

### 3.2 BCS关系式

零温能隙：
```
Δ(0) = 1.764 k_B T_c
```

能隙比：
```
2Δ(0) / (k_B T_c) ≈ 3.53
```

### 3.3 电声耦合

电子-声子耦合强度用λ描述：
```
λ = N(E_F) <I²> / (M <ω²>)
```

其中：
- N(E_F): 费米能级处态密度
- <I²>: 平均电声耦合矩阵元
- M: 离子质量
- <ω²>: 平均声子频率平方

## 4. McMillan公式

### 4.1 标准形式

McMillan (1968) 给出的T_c公式：

```
T_c = (θ_D / 1.45) exp[-1.04(1+λ) / (λ - μ*(1+0.62λ))]
```

参数说明：
- θ_D: 德拜温度
- λ: 电声耦合常数
- μ*: 库仑赝势（典型值0.10-0.15）

### 4.2 适用范围

- 弱到中等耦合: λ < 1.5
- 声子频率分布接近德拜模型
- 不考虑强关联效应

### 4.3 物理意义

指数项前：
- 分子 1+λ: 耦合强度增强效应
- 分母 λ-μ*(1+0.62λ): 电声耦合与库仑排斥的竞争

## 5. Allen-Dynes改进公式

Allen和Dynes (1975) 考虑强耦合修正：

```
T_c = (f_1 f_2 ω_log / 1.2) exp[-1.04(1+λ) / (λ - μ*(1+0.62λ))]
```

强耦合修正因子：
```
f_1 = [1 + (λ/2.46)^(3/2)]^(1/3)
f_2 = 1 + (λ/λ_1)² / [(1 + (λ/λ_1)²) + (μ*/λ_2)²]
```

其中 λ_1 ≈ 1.82, λ_2 ≈ 1.45

## 6. 铅的超导性质

### 6.1 晶体结构

- 结构: 面心立方（FCC）
- 空间群: Fm-3m (No. 225)
- 晶格常数: a = 4.95 Å
- 原子序数: Z = 82
- 价电子: 4 (6s² 6p²)

### 6.2 超导参数

| 参数 | 值 | 单位 |
|------|-----|------|
| T_c | 7.2 | K |
| θ_D | 105 | K |
| λ | 1.55 | - |
| μ* | 0.13 | - |
| Δ(0) | 1.35 | meV |
| H_c(0) | 80.3 | mT |
| λ_L(0) | 39 | nm |
| ξ_0 | 83 | nm |

### 6.3 电子结构特征

1. **费米面**: 复杂的多片费米面
2. **s-p杂化**: 强的s-p轨道杂化
3. **自旋轨道耦合**: 重元素效应显著
4. **态密度**: N(E_F) ≈ 0.8 states/eV/atom

## 7. 计算方法

### 7.1 紧束缚近似

本项目使用简化的紧束缚模型：

```
E(k) = ε_0 + Σ_<i,j> t_ij e^(ik·R_ij)
```

- ε_0: 在位能
- t_ij: 跃迁积分
- R_ij: 格点间距

### 7.2 k点采样

- 高对称线: 用于能带图
- 均匀网格: 用于态密度和费米面

### 7.3 展宽技术

高斯展宽：
```
N(E) = Σ_i 1/(σ√(2π)) exp[-(E-E_i)²/(2σ²)]
```

洛伦兹展宽：
```
N(E) = Σ_i (γ/π) / [(E-E_i)² + γ²]
```

## 8. 参考文献

### 经典文献

1. **BCS理论**
   Bardeen, J., Cooper, L. N., & Schrieffer, J. R. (1957).
   *Theory of superconductivity.*
   Physical Review, 108(5), 1175.

2. **McMillan公式**
   McMillan, W. L. (1968).
   *Transition temperature of strong-coupled superconductors.*
   Physical Review, 167(2), 331.

3. **Allen-Dynes公式**
   Allen, P. B., & Dynes, R. C. (1975).
   *Transition temperature of strong-coupled superconductors reanalyzed.*
   Physical Review B, 12(3), 905.

### DFT文献

4. **Hohenberg-Kohn定理**
   Hohenberg, P., & Kohn, W. (1964).
   *Inhomogeneous electron gas.*
   Physical Review, 136(3B), B864.

5. **Kohn-Sham方程**
   Kohn, W., & Sham, L. J. (1965).
   *Self-consistent equations including exchange and correlation effects.*
   Physical Review, 140(4A), A1133.

6. **PBE泛函**
   Perdew, J. P., Burke, K., & Ernzerhof, M. (1996).
   *Generalized gradient approximation made simple.*
   Physical Review Letters, 77(18), 3865.

### 超导材料

7. **铅的性质**
   Carbotte, J. P. (1990).
   *Properties of boson-exchange superconductors.*
   Reviews of Modern Physics, 62(4), 1027.

8. **电声耦合**
   Grimvall, G. (1981).
   *The electron-phonon interaction in metals.*
   North-Holland Publishing Company.

## 9. 延伸阅读

### 教材

- Ashcroft, N. W., & Mermin, N. D. (1976). *Solid State Physics.*
- Tinkham, M. (2004). *Introduction to Superconductivity.*
- Martin, R. M. (2004). *Electronic Structure: Basic Theory and Practical Methods.*

### 在线资源

- [Quantum ESPRESSO](https://www.quantum-espresso.org/)
- [VASP](https://www.vasp.at/)
- [Materials Project](https://materialsproject.org/)
