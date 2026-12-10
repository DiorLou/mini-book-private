# 雅可比矩阵与缝合机器人的 RCM 约束

来源为 Codex 聊天《查找黎斌的缝合机器人论文》，涵盖其中对论文式（1）、（2）和（11）的讲解。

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

$\mathbf w$ 可用于表达关节避限位或姿态调整等次要目标，原聊天所讨论的式（11）未给出作者具体如何选择 $\mathbf w$。如果目标速度超出雅可比的值域，伪逆只能给出最小二乘近似。
