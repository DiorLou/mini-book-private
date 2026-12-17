# 自适应 RCM 的导纳控制与双点力估计

套管随腹壁移动时，器械尖端仍要跟踪目标。若器械同时碰到组织，基座传感器会把两处接触都记进读数。控制器怎样知道该跟随哪一股力？先看控制器需要什么，再看传感器能提供多少信息。

## 导纳控制如何跟随入口

**远程运动中心（RCM）** 是运动学模型在杆上选定的点。记真实入口与这个点的相对位移为 $\mathbf x_c=\mathbf x_{\rm trocar}-\mathbf x_{\rm rcm}$。论文式（15）至（17）用弹簧和阻尼器模拟组织对杆的作用：

$$
\mathbf f_{\rm rcm}=K_{\rm env}\mathbf x_c+B_{\rm env}\dot{\mathbf x}_c.
$$

举例说明，横向偏差 5 mm、相对速度 10 mm/s，若刚度为 100 N/m、阻尼为 5 N·s/m，同方向的弹力和阻尼力相加得到 $0.5+0.05=0.55$ N。仿真能用已知入口位置算出这个力，实际反馈则采用传感器推算的估计值 $\hat{\mathbf f}_{\rm rcm}$。

**导纳控制**把力误差转成运动速度。令 $\mathbf d=\mathbf x_{\rm ins}-\mathbf x_{\rm ee}$，杆轴单位向量为 $\mathbf n=\mathbf d/\|\mathbf d\|$。沿杆的投影是 $\Omega=\mathbf n\mathbf n^\mathsf T$，剩下的 $P=I-\Omega$ 只保留横向分量。式（18）至（24）可以分两行读：

$$
\begin{aligned}
\mathbf v_{\rm ins}&=K_{\rm ins}(\mathbf x_{\rm desired}-\mathbf x_{\rm ins}),\\
\mathbf v_{\rm rcm}&=K_{\rm adm}P
(\hat{\mathbf f}_{\rm rcm}-\mathbf f_{\rm rcm,desired}).
\end{aligned}
$$

第一行让尖端朝目标移动。第二行沿组织施加在杆上的横向力调整 RCM。论文把**期望交互力** $\mathbf f_{\rm rcm,desired}$ 设为零，这是控制目标。入口持续移动时，要产生跟随速度仍需力误差，轴向力也会被投影滤掉。

例如杆沿 $z$ 轴，估计力为 $(1,2,3)$ N，取示意增益 $K_{\rm adm}=0.01$ m/(N·s)，就得到 $(0.01,0.02,0)$ m/s。杆转动时，投影平面也要跟着转。

把两个误差上下拼成 $\mathbf e_{\rm tot}$，令 $G=\operatorname{diag}(K_{\rm ins},K_{\rm adm}P)$。式（25）把 $G\mathbf e_{\rm tot}$ 送入[雅可比伪逆](jacobian-rcm.md)，再加上零空间速度。两路增益各自生成指令，实际关节共同执行两项任务。两项速度能同时实现的条件是合并后的指令落在总雅可比的值域内。

## 基座读数怎样区分单点和双点受力

**六维力／力矩传感器**给出三个合力分量和三个合力矩分量。先做[重力补偿](gravity-calibration.md)，把力、力矩和力臂统一到同一坐标系，力矩参考点取器械驱动模块基座。以下采用准静态平衡，忽略其他外载和接触力偶。按论文的反力符号，接触合力与合力矩为 $\mathbf F=-\bar{\mathbf f}_b$、$\mathbf M=-\bar{\mathbf m}_b$。

假设只有一个力，作用点在 $\gamma\mathbf d$，则 $\mathbf M=\gamma\mathbf d\times\mathbf F$。式（29）反推等效位置：

$$
\hat\gamma=\frac{\|\mathbf M\|}{\|\mathbf d\times\mathbf F\|}.
$$

$\eta$ 来自运动学，$\hat\gamma$ 来自受力。论文用二者是否接近来选择模型。

- **Case 1** 假设只有入口受力，此时 $\hat{\mathbf f}_{\rm rcm}=\mathbf F$。
- **Case 2** 允许尖端和入口同时受力。下标 case2 是模型编号。令入口力为零，也能表示仅尖端受力。

若合力几乎沿杆，分母接近零，测量噪声会显著影响判断。即使两者相等，也可能有轴向尖端力，因为它对基座不产生力矩。

## 六个读数为什么只能确定五个独立分量

令 $D=[\mathbf d]_\times$，即 $D\mathbf a=\mathbf d\times\mathbf a$。式（30）至（35）把合力、合力矩写在一起：

$$
\underbrace{\begin{bmatrix}I&I\\D&\eta D\end{bmatrix}}_{\Gamma}
\underbrace{\begin{bmatrix}\mathbf f_{\rm ins}\\\mathbf f_{\rm rcm}\end{bmatrix}}_{\mathbf f}
=\underbrace{\begin{bmatrix}\mathbf F\\\mathbf M\end{bmatrix}}_{\bar{\boldsymbol\xi}_b}.
$$

用第二行减去第一行左乘 $D$ 的结果，得到 $(\eta-1)D\mathbf f_{\rm rcm}=\mathbf M-D\mathbf F$。当杆长非零、两点分开时，$D$ 的秩为 2，所以 $\Gamma$ 的秩为 $3+2=5$。把尖端力加上 $a\mathbf n$，同时从入口力减去 $a\mathbf n$，所有读数都一样。

**示意算例。** 杆沿 $z$ 轴，尖端和入口离基座分别为 0.4 m 和 0.1 m。若 $F_x=5$ N、$M_y=1.1$ N·m，则

$$
f_{{\rm ins},x}+f_{{\rm rcm},x}=5,\qquad
0.4f_{{\rm ins},x}+0.1f_{{\rm rcm},x}=1.1.
$$

解得尖端横向力 2 N、入口横向力 3 N。若轴向合力为 10 N，分成 5 和 5，或 8 和 2，都符合测量。好在导纳控制只使用横向分量，两种分法给出相同的 RCM 速度指令。两处接触点越近，横向分解也越容易受噪声影响。

## 历史估计怎样补上轴向分配

式（36）和式（11）共用同一种结构。令 $N_\Gamma=I-\Gamma^\dagger\Gamma$，则

$$
\hat{\mathbf f}=\Gamma^\dagger\bar{\boldsymbol\xi}_b+N_\Gamma\boldsymbol\rho.
$$

第一项给出最小范数的最小二乘解。第二项只改变传感器无法区分的分量。设 $\mathbf f_0$ 是某个可信历史时刻的估计。按预印本式（37）字面求导，$\boldsymbol\rho=\hat{\mathbf f}-\mathbf f_0$。代回式（36）并左乘 $N_\Gamma$，两边的 $N_\Gamma\hat{\mathbf f}$ 抵消，只剩 $N_\Gamma\mathbf f_0=0$。因此这两式按字面联立无法唯一选出轴向分配。

若目标是在所有最小二乘解中选取离历史值最近的一个，可另行推导。把历史值正交投影到解集上，得到

$$
\hat{\mathbf f}=\Gamma^\dagger\bar{\boldsymbol\xi}_b+N_\Gamma\mathbf f_0
=\mathbf f_0+\Gamma^\dagger(\bar{\boldsymbol\xi}_b-\Gamma\mathbf f_0).
$$

沿用上例，若可信历史轴向力为 $(7.9,1.9)$ N，当前总和要求 10 N，最小改动就是各加 0.1 N，得到 $(8,2)$ N。这个分配依赖历史假设。若两处轴向力恰好等量反向变化，单次基座读数无法发现它。

## 论文与作者

本文式号沿用史蒂文斯理工学院机械工程系 Ehsan Nasiri 与 Long Wang 的 2024 年 UR 会议论文。课题组资料将 Nasiri 列为博士生，Wang 为课题组负责人。[预印本](https://arxiv.org/pdf/2404.04416) · [会议论文](https://doi.org/10.1109/UR61395.2024.10597442) · [课题组成员](https://longwang.in/research-group/)

同一研究方向还有 Nasiri、Srikarran Sowrirajan 与 Wang 合作的遥操作期刊论文，发表于 *International Journal of Intelligent Robotics and Applications*。[Teleoperation in robot-assisted MIS with adaptive RCM via admittance control](https://doi.org/10.1007/s41315-024-00389-0)
