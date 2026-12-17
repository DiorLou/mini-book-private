---
numbering:
  equations: false
---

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

论文用 $\mathbf x_{\rm ee}$ 表示机械臂末端位置，用 $\mathbf x_{\rm ins}$ 表示器械腕部中心。下文把后者简称为器械尖端。**远程运动中心（RCM）** 是这两个点之间按比例选定的点。

$$
\mathbf x_{\rm rcm}=\mathbf x_{\rm ee}+\eta(\mathbf x_{\rm ins}-\mathbf x_{\rm ee}),\qquad 0<\eta<1.
\tag{1}
$$

### 乘积法则为什么会多出一项？

把式（1）写成 $\mathbf x_{\rm rcm}(t)=\mathbf x_{\rm ee}(t)+\eta(t)\mathbf d_{\rm ins}(t)$，其中 $\mathbf d_{\rm ins}=\mathbf x_{\rm ins}-\mathbf x_{\rm ee}$。想象在杆上标一个点。即使杆不动，只要把标记从杆长的 25% 移到 30%，这个点的位置也会改变。求速度时，既要算杆怎么动，也要算标记沿杆怎么移动。

**第一步，对两个因子分别求导。** 上方的点表示对时间求导。对标量函数 $u(t)$ 和 $v(t)$，乘积法则是 $(uv)'=u'v+uv'$。这里 $\eta$ 是标量，$\mathbf d_{\rm ins}$ 是向量，对它的三个分量逐一使用同一条法则即可。

$$
\frac{\mathrm d}{\mathrm dt}(\eta\mathbf d_{\rm ins})
=\underbrace{\dot\eta\,\mathbf d_{\rm ins}}_{\text{比例变化}}
+\underbrace{\eta\,\dot{\mathbf d}_{\rm ins}}_{\text{端点间向量变化}}.
$$

例如杆长 0.4 m，若某一瞬间 $\dot\eta=0.1\,\mathrm{s}^{-1}$，仅比例变化就会让标记沿杆朝尖端移动，速度为 $0.4\times0.1=0.04$ m/s。即使杆长固定，杆转动时方向也会改变，因此 $\dot{\mathbf d}_{\rm ins}$ 仍可能非零。

**第二步，展开括号，合并同类项。** 两个位置之差的导数等于两个速度之差，即 $\dot{\mathbf d}_{\rm ins}=\dot{\mathbf x}_{\rm ins}-\dot{\mathbf x}_{\rm ee}$。把式（1）开头的 $\mathbf x_{\rm ee}$ 也一起求导，得到

$$
\begin{aligned}
\dot{\mathbf x}_{\rm rcm}
&=\dot{\mathbf x}_{\rm ee}+\dot\eta\,\mathbf d_{\rm ins}
  +\eta\,\dot{\mathbf d}_{\rm ins}\\
&=\dot{\mathbf x}_{\rm ee}
  +\eta(\dot{\mathbf x}_{\rm ins}-\dot{\mathbf x}_{\rm ee})
  +\mathbf d_{\rm ins}\dot\eta\\
&=\underbrace{\dot{\mathbf x}_{\rm ee}-\eta\dot{\mathbf x}_{\rm ee}}
  _{(1-\eta)\dot{\mathbf x}_{\rm ee}}
  +\eta\dot{\mathbf x}_{\rm ins}+\mathbf d_{\rm ins}\dot\eta.
\end{aligned}
$$

这就解释了 $1-\eta$ 的来源。式（1）开头贡献了一个 $\dot{\mathbf x}_{\rm ee}$，展开括号后又减去了 $\eta\dot{\mathbf x}_{\rm ee}$。

**第三步，把端点速度换成关节速度。** 两端都由同一组关节驱动，所以 $\dot{\mathbf x}_{\rm ee}=J_{\rm ee}\dot{\mathbf q}$、$\dot{\mathbf x}_{\rm ins}=J_{\rm ins}\dot{\mathbf q}$。提取共同的右因子 $\dot{\mathbf q}$，得到

$$
\begin{aligned}
\dot{\mathbf x}_{\rm rcm}
&=(1-\eta)J_{\rm ee}\dot{\mathbf q}
  +\eta J_{\rm ins}\dot{\mathbf q}+\mathbf d_{\rm ins}\dot\eta\\
&=\big[(1-\eta)J_{\rm ee}+\eta J_{\rm ins}\big]\dot{\mathbf q}
  +\mathbf d_{\rm ins}\dot\eta.
\end{aligned}
$$

**第四步，拼成分块矩阵。** 把乘 $\dot{\mathbf q}$ 的系数放在左边，把乘 $\dot\eta$ 的向量放在最后一列，再把两个速度上下排列。按行乘开就能还原上式。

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
\tag{2}
$$

$\eta$ 是虚拟几何变量。器械沿轴向进出时，穿过固定入口的杆上位置会变化。若两端沿 $\mathbf d_{\mathrm{ins}}$ 方向同速移动，端点速度的有符号分量为 $v$，端点间距为 $L$，则取 $\dot\eta=-v/L$ 可在运动学模型中使 RCM 的瞬时速度为零。要让几何模型中的 RCM 与真实套管入口对应，还需要施加约束或实施控制。

## 两个速度约束怎样合并

把式（2）的几何量和系数分别写出。第一块有 $n$ 列，最后一列只乘 $\dot\eta$。

$$
\mathbf d_{\rm ins}=\mathbf x_{\rm ins}-\mathbf x_{\rm ee}
\tag{3}
$$

$$
J_{\rm rcm}(\mathbf q,\eta)=\begin{bmatrix}J_{\rm ee}+\eta(J_{\rm ins}-J_{\rm ee}) & \mathbf d_{\rm ins}\end{bmatrix}
\tag{4}
$$

器械尖端的位置只由实体关节决定。

$$
\dot{\mathbf x}_{\rm ins}=J_{\rm ins}(\mathbf q)\dot{\mathbf q}
\tag{5}
$$

记 $\mathbf u=[\dot{\mathbf q}^{\mathsf T},\dot\eta]^{\mathsf T}$。控制器分别指定 RCM 和尖端的速度，以下把两个指令简记为 $\mathbf v_{\rm rcm}$ 和 $\mathbf v_{\rm ins}$。

$$
J_{\rm rcm}(\mathbf q,\eta)\mathbf u=\dot{\mathbf x}_{\rm rcm,cmd}=\mathbf v_{\rm rcm}
\tag{6}
$$

$$
J_{\rm ins}(\mathbf q)\dot{\mathbf q}=\dot{\mathbf x}_{\rm ins,cmd}=\mathbf v_{\rm ins}
\tag{7}
$$

把式（7）放在上面、式（6）放在下面。为让两行都能乘同一个 $\mathbf u$，给尖端雅可比补一列零。

$$
J_{\rm total}(\mathbf q,\eta)\mathbf u=\dot{\mathbf x}_{\rm cmd}
\tag{8}
$$

$$
J_{\rm total}=\begin{bmatrix}J_{\rm ins}&0_{3\times1}\\(1-\eta)J_{\rm ee}+\eta J_{\rm ins}&\mathbf d_{\rm ins}\end{bmatrix}
\tag{9}
$$

$$
\dot{\mathbf x}_{\rm cmd}=\begin{bmatrix}\mathbf v_{\rm ins}\\\mathbf v_{\rm rcm}\end{bmatrix}
\tag{10}
$$

## 用伪逆求速度，用零空间处理冗余

从式（8）反求速度。第一项给出基本解，第二项利用自由向量 $\mathbf w$ 调整关节运动。

$$
\mathbf u_{\rm cmd}=J_{\rm total}^\dagger\dot{\mathbf x}_{\rm cmd}+(I-J_{\rm total}^\dagger J_{\rm total})\mathbf w.
\tag{11}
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

论文选取期望比例 $\eta_0=0.25$。式（12）的代价衡量当前比例偏离这个值的程度。

$$
L=\tfrac12(\eta-\eta_0)^\mathsf T(\eta-\eta_0)=\tfrac12(\eta-\eta_0)^2
\tag{12}
$$

把关节变量与 $\eta$ 当作独立坐标。只有最后一个偏导数可能非零，因为代价只显式依赖 $\eta$。原文写作

$$
\mathbf w=\nabla_{(\mathbf q,\eta)}L
\tag{13}
$$

$$
\mathbf w=[0,0,0,0,0,0,0,\eta-\eta_0]^\mathsf T.
\tag{14}
$$

**符号核对。** 记上述梯度为 $\mathbf g$。由 $N^\mathsf T=N$ 和 $N^2=N$，可得 $\mathbf g^\mathsf T N\mathbf g=\|N\mathbf g\|^2$。式（11）把投影项加到主解上，因此原文的正梯度对代价变化率的贡献非负。

单看次任务，取 $\mathbf w=-k\mathbf g$、$k>0$，则 $\dot L_{\rm sec}=-k\|N\mathbf g\|^2\leq0$。原式的正号给出相反方向。这个推导也说明了一个限制。若杆长 $L_d$ 固定，$\|\mathbf x_{\rm ins}-\mathbf x_{\rm rcm}\|=(1-\eta)L_d$，同时固定两点便固定了 $\eta$。此时 $N\mathbf g=0$，即使有两个冗余自由度，也无法单独改变插入比例。

主任务速度如何生成，见[自适应 RCM 的导纳控制与双点力估计](rcm-force-estimation.md)。
