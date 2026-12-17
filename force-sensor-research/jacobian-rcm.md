# 雅可比矩阵与缝合机器人的 RCM 约束

器械穿过套管时，杆可以沿轴向滑动，尖端还要跟踪目标。七个关节该怎样配合？以下公式编号沿用 Nasiri 和 Wang 的[自适应 RCM 论文](https://arxiv.org/pdf/2404.04416)。

## 从关节速度到末端速度

设关节变量为 $\mathbf q=(q_1,\ldots,q_n)^{\mathsf T}$，末端位置为 $\mathbf x(\mathbf q)=(x,y,z)^{\mathsf T}$。位置雅可比矩阵 $J=\partial\mathbf x/\partial\mathbf q$ 把各个输出对各个输入的偏导数排成一个 $3\times n$ 矩阵。第 $i$ 列表示在当前姿态下，第 $i$ 个关节以单位速度运动时对末端线速度的贡献。

$$
\Delta\mathbf x\approx J(\mathbf q)\Delta\mathbf q,\qquad
\dot{\mathbf x}=J(\mathbf q)\dot{\mathbf q}.
$$

以长度为 $L$ 的平面连杆为例，杆尖位置为 $(L\cos q,L\sin q)$，因此 $J(q)=(-L\sin q,L\cos q)^{\mathsf T}$。杆水平朝右时，正向转动使杆尖瞬时向上。杆竖直朝上时，同样的转动使杆尖瞬时向左。若杆水平朝右、$L=0.2\,\mathrm m$、$\dot q=0.5\,\mathrm{rad/s}$，杆尖向上的速度为 $0.1\,\mathrm{m/s}$。

## RCM 雅可比如何得到

远程运动中心（RCM）在线段上的位置由比例参数 $\eta$ 表示。记 $\mathbf d_{\mathrm{ins}}=\mathbf x_{\mathrm{ins}}-\mathbf x_{\mathrm{ee}}$，则论文式（1）为

$$
\mathbf x_{\mathrm{rcm}}=\mathbf x_{\mathrm{ee}}+\eta\mathbf d_{\mathrm{ins}}.
$$

由于两个端点和 $\eta$ 都可以随时间变化，用乘积法则求导，再代入两端点的平移雅可比，得到式（2）。

$$
\begin{aligned}
\dot{\mathbf x}_{\mathrm{rcm}}
&=(1-\eta)\dot{\mathbf x}_{\mathrm{ee}}+\eta\dot{\mathbf x}_{\mathrm{ins}}
  +\mathbf d_{\mathrm{ins}}\dot\eta\\
&=\underbrace{\begin{bmatrix}
(1-\eta)J_{\mathrm{ee}}+\eta J_{\mathrm{ins}} & \mathbf d_{\mathrm{ins}}
\end{bmatrix}}_{J_{\mathrm{rcm}}\in\mathbb R^{3\times(n+1)}}
\begin{bmatrix}\dot{\mathbf q}\\\dot\eta\end{bmatrix}.
\end{aligned}
$$

$\eta$ 是虚拟几何变量。器械沿轴向进出时，穿过固定入口的杆上位置会变化。若两端沿 $\mathbf d_{\mathrm{ins}}$ 方向同速移动，端点速度的有符号分量为 $v$，端点间距为 $L$，则取 $\dot\eta=-v/L$ 可在运动学模型中使 RCM 的瞬时速度为零。要让几何模型中的 RCM 与真实套管入口对应，还需要施加约束或实施控制。

## 用伪逆求速度，用零空间处理冗余

记 $\mathbf u=[\dot{\mathbf q}^{\mathsf T},\dot\eta]^{\mathsf T}$。总任务雅可比 $J_{\mathrm{total}}$ 将 $\mathbf u$ 映射为任务速度。论文式（11）的速度指令可写成

$$
\mathbf u_{\mathrm{cmd}}
=J_{\mathrm{total}}^\dagger\dot{\mathbf x}_{\mathrm{cmd}}
+\left(I-J_{\mathrm{total}}^\dagger J_{\mathrm{total}}\right)\mathbf w.
$$

当指令速度可实现时，摩尔–彭若斯伪逆给出满足任务要求的最小欧氏范数解。设 $N=I-J_{\mathrm{total}}^\dagger J_{\mathrm{total}}$，则 $J_{\mathrm{total}}N=0$，所以加上 $N\mathbf w$ 不会改变模型中的瞬时任务速度。举例来说，若任务是 $u_1+u_2=1$，伪逆给出 $(0.5,0.5)$，加上零空间分量 $(0.3,-0.3)$ 后得到 $(0.8,0.2)$，两项之和仍为 1。

## 伪逆为什么给出最小范数解

把上例的所有解写成 $(0.5+a,0.5-a)$，速度的平方和就是 $0.5+2a^2$。只有 $a=0$ 时最小。这里的**欧氏范数**指向量到原点的距离。它受单位和尺度影响，关节角速度和比例变化率直接放在一起算，无法据此判断电机耗能。

一般地，令 $J=J_{\mathrm{total}}$，任务速度为 $\mathbf v$。当 $J$ 满行秩时，

$$
\mathbf u_0=J^\mathsf T(JJ^\mathsf T)^{-1}\mathbf v,\qquad
J\mathbf u_0=\mathbf v.
$$

任意其他解都可写成 $\mathbf u_0+\mathbf z$，其中 $J\mathbf z=0$。由于 $\mathbf u_0$ 是 $J$ 的行向量的线性组合，它与 $\mathbf z$ 正交。两者相加后，范数平方恰好多出 $\|\mathbf z\|^2$。如果目标速度超出 $J$ 的值域，伪逆先最小化任务残差，再从中选范数最小的解。

## 七个关节为什么还剩两个自由度

尖端位置占三个独立约束。套管限制杆横向移动，允许沿轴向滑动，因此对实体关节再施加两个独立约束。也可以把 $\dot\eta$ 一起算进去。式（11）的增广系统有八个速度变量，尖端和 RCM 各有三个速度分量。总雅可比满行秩时，两种算法给出同一结果：

$$
7-3-2=8-\operatorname{rank}(J)=8-6=2.
$$

**零空间投影** $N=I-J^\dagger J$ 把候选速度投到所有满足 $J\mathbf z=0$ 的方向上。因为 $JN=0$ 且 $N^2=N$，投影后的速度对主任务的瞬时贡献为零，再投影一次结果相同。

## 零空间能让插入比例回到 0.25 吗？

式（12）取 $L=(\eta-0.25)^2/2$。梯度 $\mathbf g=\nabla_{(\mathbf q,\eta)}L$ 只有最后一项 $\eta-0.25$ 可能非零。原文式（13）至（14）写 $\mathbf w=\mathbf g$，式（11）把投影项加到主解上。若要降低代价，需要核对这个符号。

单看次任务，取 $\mathbf w=-k\mathbf g$、$k>0$，则 $\dot L_{\rm sec}=-k\|N\mathbf g\|^2\leq0$。原式的正号给出相反方向。这个推导也说明了一个限制。若杆长 $L_d$ 固定，$\|\mathbf x_{\rm ins}-\mathbf x_{\rm rcm}\|=(1-\eta)L_d$，同时固定两点便固定了 $\eta$。此时 $N\mathbf g=0$，即使有两个冗余自由度，也无法单独改变插入比例。

主任务速度如何生成，见[自适应 RCM 的导纳控制与双点力估计](rcm-force-estimation.md)。
