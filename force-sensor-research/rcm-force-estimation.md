---
numbering:
  equations: false
---

# 自适应 RCM 的导纳控制与双点力估计

套管随腹壁移动时，器械尖端仍要跟踪目标。若器械同时碰到组织，基座传感器会把两处接触都记进读数。控制器怎样知道该跟随哪一股力？先看控制器需要什么，再看传感器能提供多少信息。

## 导纳控制如何跟随入口

沿用[运动学笔记](jacobian-rcm.md)的符号，**远程运动中心（RCM）** 是模型在器械杆上选定的点。用弹簧和阻尼器描述入口附近的组织，单方向的关系为 $f=k\Delta x+b\Delta\dot x$。推广到三维，式（15）把组织作用在杆上的力写成相对位移和相对速度两项。

$$
\mathbf f_{\rm rcm}=K_{\rm env}\mathbf x_e+B_{\rm env}\dot{\mathbf x}_e
\tag{15}
$$

$$
\mathbf x_e=\mathbf x_{\rm trocar}-\mathbf x_{\rm rcm}
\tag{16}
$$

$$
\dot{\mathbf x}_e=\dot{\mathbf x}_{\rm trocar}-\dot{\mathbf x}_{\rm rcm}
\tag{17}
$$

举例说明，横向偏差 5 mm、相对速度 10 mm/s，若刚度为 100 N/m、阻尼为 5 N·s/m，同方向的弹力和阻尼力相加得到 $0.5+0.05=0.55$ N。仿真能用已知入口位置算出这个力，实际反馈则采用传感器推算的估计值 $\hat{\mathbf f}_{\rm rcm}$。

**导纳控制**把力误差转成速度。记 $\mathbf d=\mathbf d_{\rm ins}=\mathbf x_{\rm ins}-\mathbf x_{\rm ee}$。下面的 $\Omega$ 投影到杆轴，$P=I-\Omega$ 投影到垂直于杆的平面。

$$
\mathbf v_{\rm rcm}=K_{\rm adm}(I-\Omega)\mathbf f_{e,\rm rcm}
\tag{18}
$$

$$
\Omega=\mathbf n\mathbf n^\mathsf T,\qquad \mathbf n=\frac{\mathbf d}{\|\mathbf d\|}
\tag{19}
$$

$$
\mathbf f_{e,\rm rcm}=\hat{\mathbf f}_{\rm rcm}-\mathbf f_{\rm rcm,desired}
\tag{20}
$$

因为 $\mathbf n^\mathsf T\mathbf n=1$，所以 $P\mathbf n=0$。把标量导纳增益与投影合并，得到横向增益矩阵。

$$
K_{\rm adm\perp}=K_{\rm adm}(I-\Omega)=K_{\rm adm}P\in\mathbb R^{3\times3}
\tag{21}
$$

按式（10）的顺序，先放尖端速度，再放入口速度。

$$
\dot{\mathbf x}_{\rm cmd}=\begin{bmatrix}K_{\rm ins}&0\\0&K_{\rm adm\perp}\end{bmatrix}\mathbf e_{\rm tot}
\tag{22}
$$

$$
\mathbf e_{\rm tot}=\begin{bmatrix}\mathbf x_{\rm desired}-\mathbf x_{\rm ins}\\\hat{\mathbf f}_{\rm rcm}-\mathbf f_{\rm rcm,desired}\end{bmatrix}
\tag{23}
$$

将式（23）代入式（22），逐行相乘可得

$$
\begin{aligned}
\mathbf v_{\rm ins}&=K_{\rm ins}(\mathbf x_{\rm desired}-\mathbf x_{\rm ins}),\\
\mathbf v_{\rm rcm}&=K_{\rm adm}P(\hat{\mathbf f}_{\rm rcm}-\mathbf f_{\rm rcm,desired}).
\end{aligned}
$$

第一行让尖端朝目标移动。第二行沿组织施加在杆上的横向力调整 RCM。论文把**期望交互力** $\mathbf f_{\rm rcm,desired}$ 设为零，这是控制目标。入口持续移动时，要产生跟随速度仍需力误差，轴向力也会被投影滤掉。

例如杆沿 $z$ 轴，估计力为 $(1,2,3)$ N，取示意增益 $K_{\rm adm}=0.01$ m/(N·s)，就得到 $(0.01,0.02,0)$ m/s。杆转动时，投影平面也要跟着转。

把式（22）的分块矩阵记为 $G$。上半部分增益单位是 $\mathrm{s}^{-1}$，下半部分是 $\mathrm{m/(N\,s)}$，两行输出都是速度。

$$
G=\begin{bmatrix}K_{\rm ins}&0_{3\times3}\\0_{3\times3}&K_{\rm adm\perp}\end{bmatrix}
\tag{24}
$$

将 $\dot{\mathbf x}_{\rm cmd}=G\mathbf e_{\rm tot}$ 代回式（11），得到关节与插入比例的速度指令。

$$
\begin{bmatrix}\dot{\mathbf q}\\\dot\eta\end{bmatrix}_{\rm cmd,adm}=J_{\rm total}^\dagger G\mathbf e_{\rm tot}+(I-J_{\rm total}^\dagger J_{\rm total})\mathbf w.
\tag{25}
$$

两路指令能同时实现的条件是 $G\mathbf e_{\rm tot}$ 落在总雅可比的值域内。接下来需要求出式（23）用到的入口力估计值。

## 基座读数怎样区分单点和双点受力

**六维力／力矩传感器**给出三个合力分量和三个合力矩分量。先做[重力补偿](gravity-calibration.md)，把力、力矩和力臂统一到同一坐标系，力矩参考点取器械驱动模块基座。以下采用准静态平衡，忽略其他外载和接触力偶。按论文的反力符号，接触合力与合力矩为 $\mathbf F=-\bar{\mathbf f}_b$、$\mathbf M=-\bar{\mathbf m}_b$。

先假设杆上只有一个未知力，力臂为 $\mathbf r'$。分别写出力平衡和力矩平衡。

$$
\mathbf f_b+\mathbf f_{\rm unknown}=0
\tag{26}
$$

$$
\mathbf m_b+\mathbf r'(t)\times\mathbf f_{\rm unknown}=0
\tag{27}
$$

$$
\mathbf r'(t)=\gamma(t)\mathbf d_{\rm ins}(t),\qquad 0<\gamma<1
\tag{28}
$$

由式（26）消去未知力，再代入式（28），得 $\mathbf m_b=\gamma\mathbf d\times\mathbf f_b$。取模并代入测量值，得到等效作用点比例。

$$
\hat\gamma(t)=\frac{\|\bar{\mathbf m}_b\|}{\|\mathbf d_{\rm ins}(t)\times\bar{\mathbf f}_b\|}
\tag{29}
$$

$\eta$ 来自运动学，$\hat\gamma$ 来自受力。论文用二者是否接近来选择模型。

- **Case 1** 假设只有入口受力，此时 $\hat{\mathbf f}_{\rm rcm}=\mathbf F$。
- **Case 2** 允许尖端和入口同时受力。下标 case2 是模型编号。令入口力为零，也能表示仅尖端受力。

若合力几乎沿杆，分母接近零，测量噪声会显著影响判断。即使 $\hat\gamma=\eta$，也可能有轴向尖端力，因为它对基座不产生力矩。

## 六个读数为什么只能确定五个独立分量

双点模型仍以基座为力矩参考点。按论文的几何简化，尖端力臂为 $\mathbf d_{\rm ins}$，入口力臂为 $\mathbf r$。

$$
\mathbf f_b+\mathbf f_{\rm rcm}+\mathbf f_{\rm ins}=0
\tag{30}
$$

$$
\mathbf m_b+\mathbf r(t)\times\mathbf f_{\rm rcm}+\mathbf d_{\rm ins}(t)\times\mathbf f_{\rm ins}=0
\tag{31}
$$

$$
\mathbf r(t)=\eta(t)\mathbf d_{\rm ins}(t)
\tag{32}
$$

将式（32）代入式（31），用 $[\mathbf v]_\times\mathbf a=\mathbf v\times\mathbf a$ 把叉乘改写成矩阵乘法。论文式（33）把两个平衡方程叠在一起。虚线上方表示合力，下方表示合力矩。左列对应尖端，右列对应入口。每个分块都是 $3\times3$ 矩阵，$I_3$ 为单位矩阵。

$$
\underbrace{
\left[\begin{array}{c:c}
I_3 & I_3 \\
\hdashline
[\mathbf d_{\rm ins}(t)]_\times &
\eta(t)[\mathbf d_{\rm ins}(t)]_\times
\end{array}\right]
}_{\triangleq\,\Gamma(t)}
\underbrace{
\begin{bmatrix}\mathbf f_{\rm ins}\\\mathbf f_{\rm rcm}\end{bmatrix}
}_{\triangleq\,\mathbf f_{\rm case2}}
=
\underbrace{
\begin{bmatrix}-\mathbf f_b\\-\mathbf m_b\end{bmatrix}
}_{\triangleq\,\boldsymbol\xi_b}
\tag{33}
$$

下括号里的 $\triangleq$ 表示“定义为”。依次用力估计矩阵、待求的两处力和基座反力与反力矩的负值代替三个括号，就得到式（34）。

$$
\Gamma(t)\,\mathbf f_{\rm case2}=\boldsymbol\xi_b
\tag{34}
$$

下文简记 $\mathbf f=\mathbf f_{\rm case2}$、$\mathbf d=\mathbf d_{\rm ins}(t)$、$D=[\mathbf d]_\times$。叉乘矩阵满足 $D\mathbf a=\mathbf d\times\mathbf a$。代入传感器测量值时，右端写成 $\bar{\boldsymbol\xi}_b=[\mathbf F^\mathsf T,\mathbf M^\mathsf T]^\mathsf T$。

式（35）给出了叉乘矩阵的具体写法。它的符号对应左边的向量叉乘右边的向量。

$$
[\mathbf v]_\times=\begin{bmatrix}0&-v_3&v_2\\v_3&0&-v_1\\-v_2&v_1&0\end{bmatrix}
\tag{35}
$$

对满足平衡方程的读数，用第二行减去第一行左乘 $D$ 的结果，得到 $(\eta-1)D\mathbf f_{\rm rcm}=\mathbf M-D\mathbf F$。当杆长非零、两点分开时，$D$ 的秩为 2，所以 $\Gamma$ 的秩为 $3+2=5$。把尖端力加上 $a\mathbf n$，同时从入口力减去 $a\mathbf n$，所有读数都一样。

**示意算例。** 杆沿 $z$ 轴，尖端和入口离基座分别为 0.4 m 和 0.1 m。若 $F_x=5$ N、$M_y=1.1$ N·m，则

$$
f_{{\rm ins},x}+f_{{\rm rcm},x}=5,\qquad
0.4f_{{\rm ins},x}+0.1f_{{\rm rcm},x}=1.1.
$$

解得尖端横向力 2 N、入口横向力 3 N。若轴向合力为 10 N，分成 5 和 5，或 8 和 2，都符合测量。好在导纳控制只使用横向分量，两种分法给出相同的 RCM 速度指令。两处接触点越近，横向分解也越容易受噪声影响。

## 历史估计怎样补上轴向分配

式（36）和式（11）结构相同。这里零空间中的变化保留传感器读数，式（11）中的变化保留任务速度。

$$
\hat{\mathbf f}_{\rm case2}=\Gamma^\dagger(t)\bar{\boldsymbol\xi}_b+(I-\Gamma^\dagger(t)\Gamma(t))\boldsymbol\rho
\tag{36}
$$

设 $\mathbf f_0=\mathbf f_{\rm case2}^{(t_0)}$ 是可信历史时刻的估计。式（37）对与历史值的距离平方求梯度，式（38）规定分量顺序和测量符号。

$$
\boldsymbol\rho=\left.\nabla_{\mathbf f}\left(\tfrac12\|\mathbf f-\mathbf f_0\|^2\right)\right|_{\mathbf f=\hat{\mathbf f}}=\hat{\mathbf f}-\mathbf f_0
\tag{37}
$$

$$
\hat{\mathbf f}=\hat{\mathbf f}_{\rm case2}\triangleq\begin{bmatrix}\hat{\mathbf f}_{\rm ins}\\\hat{\mathbf f}_{\rm rcm}\end{bmatrix},\qquad \bar{\boldsymbol\xi}_b\triangleq\begin{bmatrix}-\bar{\mathbf f}_b\\-\bar{\mathbf m}_b\end{bmatrix}
\tag{38}
$$

**联立检查。** 记 $N_\Gamma=I-\Gamma^\dagger\Gamma$。用 $N_\Gamma\Gamma^\dagger=0$ 和 $N_\Gamma^2=N_\Gamma$，将式（37）代回式（36）并左乘 $N_\Gamma$，得到

$$
N_\Gamma\hat{\mathbf f}=N_\Gamma\hat{\mathbf f}-N_\Gamma\mathbf f_0.
$$

若 $N_\Gamma\mathbf f_0\ne0$，等式矛盾。若它为零，等式恒成立，轴向分配仍然不唯一。

若目标是在所有最小二乘解中选取离历史值最近的一个，可另行推导。把历史值正交投影到解集上，得到

$$
\hat{\mathbf f}=\Gamma^\dagger\bar{\boldsymbol\xi}_b+N_\Gamma\mathbf f_0
=\mathbf f_0+\Gamma^\dagger(\bar{\boldsymbol\xi}_b-\Gamma\mathbf f_0).
$$

沿用上例，若可信历史轴向力为 $(7.9,1.9)$ N，当前总和要求 10 N，最小改动就是各加 0.1 N，得到 $(8,2)$ N。这个分配依赖历史假设。若两处轴向力恰好等量反向变化，单次基座读数无法发现它。

## 仿真增益与投影的核对

预印本仿真部分列出以下增益，前文算例中的数值只用于说明计算。

$$
K_{\rm ins}=\operatorname{diag}(20,20,20)
\tag{39}
$$

$$
K_{\rm adm\perp}=\operatorname{diag}(0.1,0.1,0.1)
\tag{40}
$$

式（40）按原文保留。它与式（21）存在差异。用杆轴单位向量 $\mathbf n$ 检验，式（21）的输出为零，式（40）的输出为 $0.1\mathbf n$。若把 0.1 视为投影前的标量增益，按式（18）计算应使用 $0.1(I-\mathbf n\mathbf n^\mathsf T)$。杆沿 $z$ 轴时，这给出 $\operatorname{diag}(0.1,0.1,0)$。仅凭两式无法确认仿真程序在哪一步施加了投影。

## 论文与作者

本文式号沿用史蒂文斯理工学院机械工程系 Ehsan Nasiri 与 Long Wang 的 2024 年 UR 会议论文。课题组资料将 Nasiri 列为博士生，Wang 为课题组负责人。[预印本](https://arxiv.org/pdf/2404.04416) · [会议论文](https://doi.org/10.1109/UR61395.2024.10597442) · [课题组成员](https://longwang.in/research-group/)

同一研究方向还有 Nasiri、Srikarran Sowrirajan 与 Wang 合作的遥操作期刊论文，发表于 *International Journal of Intelligent Robotics and Applications*。[Teleoperation in robot-assisted MIS with adaptive RCM via admittance control](https://doi.org/10.1007/s41315-024-00389-0)
