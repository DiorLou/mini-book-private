"""Wrist F/T calibration with unknown gravity direction (NumPy only).

Run demo: python force_calibration_example.py
Real data: python force_calibration_example.py --csv measurements.csv

CSV columns (force N, torque Nm):
fx,fy,fz,tx,ty,tz,b00,b01,b02,b10,b11,b12,b20,b21,b22
B maps FLANGE coordinates to BASE coordinates: v_base = B @ v_flange.
R returned here maps SENSOR coordinates to FLANGE coordinates.

Use stationary, noncontact samples and a fixed rigid payload. Sensor offsets
must already be removed WITHOUT removing the payload gravity. This example
does not estimate offsets, gains, dynamic forces, or TCP position.

Based on Section 3.4 of arXiv:1904.06158; independently implemented, with
multiple initializations and held-out validation added for practical use.
"""
import argparse
import numpy as np


def project_rotation(M):
    # 分解得到两个正交基。略去伸缩量，只保留朝向信息。
    U, _, Vt = np.linalg.svd(M)
    D = np.eye(3)
    # 若 U @ Vt 是镜像，就沿最小奇异值对应的方向翻转一次。
    D[2, 2] = np.linalg.det(U @ Vt)
    return U @ D @ Vt


def skew(v):
    # 用矩阵乘法表达叉积，使 skew(v) @ w 等于 v × w。
    x, y, z = v
    return np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])


def random_rotation(rng):
    # 将随机矩阵投影成数学上的旋转，用于模拟姿态或初始化。
    return project_rotation(rng.normal(size=(3, 3)))


def estimate_center_of_mass(B, torques, R, h):
    """Return COM along flange axes, COM along sensor axes, and torque RMSE.

    Both positions are measured from the sensor origin in metres.
    B is (N, 3, 3), torques is (N, 3) in N·m, R is (3, 3), and h is (3,) in N.
    """
    B, torques, R, h = (np.asarray(x, dtype=float) for x in (B, torques, R, h))
    if B.ndim != 3 or B.shape[1:] != (3, 3) or len(B) < 2:
        raise ValueError('Expected B of shape (N, 3, 3) with at least two poses.')
    if torques.shape != (len(B), 3) or R.shape != (3, 3) or h.shape != (3,):
        raise ValueError('Expected torques (N, 3), R (3, 3), and h (3,).')
    if not all(np.isfinite(x).all() for x in (B, torques, R, h)):
        raise ValueError('Expected finite inputs.')

    # h 是底座下的重力，包含大小和方向。重心偏移由力矩提供约束。
    forces_flange = B.transpose(0, 2, 1) @ h
    # 每行右乘 R 等价于列向量左乘 R.T，把预测重力转回传感器轴。
    forces_sensor = forces_flange @ R
    # r × F = -skew(F) @ r。每个块的三行分别预测 Tx、Ty、Tz。
    blocks = [-skew(force) for force in forces_sensor]
    design = np.vstack(blocks)
    # 力矩读数已在传感器坐标系下，直接逐组展开，与 design 的行对应。
    observed = torques.reshape(-1)
    r_sensor, _, rank, _ = np.linalg.lstsq(design, observed, rcond=None)
    # 平行的重力方向无法约束沿该方向的重心偏移。
    if rank < 3:
        raise ValueError('Insufficient diversity to identify center of mass.')

    # 先求传感器原点到重心的向量，再用法兰轴表示同一向量。
    r_flange = R @ r_sensor
    torque_rmse = np.sqrt(np.mean((design @ r_sensor - observed) ** 2))
    return r_flange, r_sensor, torque_rmse


def calibrate(forces, torques, B, starts=24, seed=42):
    """Return R_sensor_to_flange, weight_in_base_N, COM_in_sensor_m.

    Model: R @ f_i = B_i.T @ h; tau_i = r_sensor cross f_i.
    Uses relaxed linear least squares then SO(3) projection, as in the paper.
    """
    # 转成浮点数组。前两项每行是一组三轴读数，B 每组是一张 3×3 姿态矩阵。
    forces, torques, B = map(lambda x: np.asarray(x, dtype=float),
                             (forces, torques, B))
    n = len(forces)
    if forces.shape != (n, 3) or torques.shape != (n, 3) or B.shape != (n, 3, 3):
        raise ValueError('Expected forces/torques Nx3 and B Nx3x3.')
    if n < 6 or not all(np.isfinite(x).all() for x in (forces, torques, B)):
        raise ValueError('Need at least 6 finite samples (prefer 20+ diverse poses).')
    # 合法旋转的三根轴相互垂直且为单位向量，行列式为 +1 保证右手系。
    if not np.allclose(B.transpose(0, 2, 1) @ B, np.eye(3), atol=1e-5) or not np.allclose(np.linalg.det(B), 1, atol=1e-5):
        raise ValueError('B must contain proper rotation matrices, not Euler angles.')
    # 采了 100 次还能做 SVD 吗？可以：100×3 的力矩阵仍返回三个奇异值。
    # 如果 100 次都测到 [0, 0, -20] N，奇异值为 [200, 0, 0] N。
    # 重复测量能帮助估计该姿态的均值，改变朝向才能补充新的方向信息。
    s = np.linalg.svd(forces, compute_uv=False)
    # 最弱方向太弱时拒绝拟合。这是粗筛，全零输入会让严格小于判断失效。
    if s[-1] < s[0] * 1e-4:
        raise ValueError('Insufficient force-direction diversity; collect more tilted poses.')

    # 仅交换末两维，相当于每组 B[i].T，方向由法兰→底座反转为底座→法兰。
    A = B.transpose(0, 2, 1)
    rng = np.random.default_rng(seed)
    best = None
    # 先试两个坐标系对齐的情况，再尝试随机初值，缓解对起点的依赖。
    for start in range(starts):
        R = np.eye(3) if start == 0 else random_rotation(rng)
        # 行向量右乘 R.T 进入法兰，再由各自的 B 旋到底座。理想情况下各组重合。
        h = np.mean(np.einsum('nij,nj->ni', B, forces @ R.T), axis=0)
        for iteration in range(1000):
            # 固定 h，按组计算 A[i] @ h，得到法兰坐标下的拟合目标（N×3）。
            target = np.einsum('nij,j->ni', A, h)
            # forces @ R.T = target; first solve unconstrained, then project.
            # 最小二乘返回右乘系数。取转置后得到列向量约定的 M，再投影成旋转。
            M = np.linalg.lstsq(forces, target, rcond=None)[0].T
            R_new = project_rotation(M)
            # 固定新旋转，对转到底座的每组三轴力逐列平均，更新重量向量（N）。
            h_new = np.mean(np.einsum('nij,nj->ni', B, forces @ R_new.T), axis=0)
            # 用参数变化判断何时停止。变化小仅表示迭代趋稳。
            delta = np.linalg.norm(R_new - R) + np.linalg.norm(h_new - h) / max(np.linalg.norm(h_new), 1.)
            R, h = R_new, h_new
            if delta < 1e-11:
                break
        # 比较法兰坐标下的测量力与预测重力。达到迭代上限的结果也参与评分。
        residual = forces @ R.T - np.einsum('nij,j->ni', A, h)
        score = np.mean(residual ** 2)
        if best is None or score < best[0]:
            best = score, R, h, iteration + 1

    _, R, h, iterations = best
    # 补偿在传感器坐标系下进行，因此保留沿传感器轴表示的重心。
    _, r_sensor, _ = estimate_center_of_mass(B, torques, R, h)
    return R, h, r_sensor, iterations


def compensate(forces, torques, B, R, h, r):
    """Subtract modeled payload gravity; output remains in SENSOR frame."""
    # nji 用 B 的最后两维转置逐样本变换，同 A @ h，再右乘 R 得到传感器分量。
    f_gravity = np.einsum('nji,j->ni', B, h) @ R
    # 每组力与同一个重心偏移一起产生力矩，扣除后仍在传感器坐标中。
    t_gravity = np.cross(r, f_gravity)
    return forces - f_gravity, torques - t_gravity


def load_csv(path):
    # 按表头读数，并把单行情况也保留成数组，便于统一按列处理。
    data = np.atleast_1d(np.genfromtxt(path, delimiter=',', names=True, encoding='utf-8-sig'))
    names = ['fx', 'fy', 'fz', 'tx', 'ty', 'tz'] + [f'b{i}{j}' for i in range(3) for j in range(3)]
    missing = set(names) - set(data.dtype.names or ())
    if missing:
        raise ValueError(f'Missing CSV columns: {sorted(missing)}')
    # 按规定列顺序组装数据。最后九列依行恢复成法兰到机器人底座的旋转矩阵。
    values = np.column_stack([data[name] for name in names])
    return values[:, :3], values[:, 3:6], values[:, 6:].reshape(-1, 3, 3)


def demo_data():
    rng = np.random.default_rng(7)
    R = random_rotation(rng)
    # 先归一化方向，再乘 2 × 9.81，得到 N 为单位的重量向量。
    direction = np.array([0.25, -0.35, -0.90])
    h = 2.0 * 9.81 * direction / np.linalg.norm(direction)
    r = np.array([0.03, -0.02, 0.12])
    B = np.array([random_rotation(rng) for _ in range(100)])
    f = np.einsum('nji,j->ni', B, h) @ R
    t = np.cross(r, f)
    # 以干净数据生成力矩后，再分别给六个测量通道加入噪声。
    f += rng.normal(0, 0.02, f.shape)
    t += rng.normal(0, 0.002, t.shape)
    return f, t, B, R, h, r


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--csv', help='Stationary, noncontact, bias-corrected measurements')
    args = parser.parse_args()
    np.set_printoptions(precision=6, suppress=True)
    if args.csv:
        f, t, B = load_csv(args.csv)
    else:
        f, t, B, R_true, h_true, r_true = demo_data()
        print('SYNTHETIC DEMO: 2 kg payload, unknown tilted gravity, noisy samples')
    rng = np.random.default_rng(123)
    # 用固定种子打乱样本，留出未参与拟合的姿态来评估补偿残差。
    order = rng.permutation(len(f))
    cut = max(6, int(0.8 * len(f)))
    # 这里实际允许 7 组（6 组拟合、1 组验证），报错文字沿用原示例。
    if cut >= len(f):
        raise ValueError('Need at least 8 samples for calibration plus held-out validation.')
    train, test = order[:cut], order[cut:]
    R, h, r, iters = calibrate(f[train], t[train], B[train])
    print('R_sensor_to_flange =\n', R)
    print('Weight vector in base (N):', h)
    print('Gravity unit direction in base:', h / np.linalg.norm(h))
    # 重量向量的模长除以重力加速度，得到 kg 为单位的质量。
    print('Estimated mass (kg):', np.linalg.norm(h) / 9.81)
    print('Center of mass in SENSOR frame (m):', r)
    print('Iterations of selected start:', iters)
    # RMSE 将验证姿态的所有分量统一聚合，量纲与输入相同。
    fc, tc = compensate(f[test], t[test], B[test], R, h, r)
    print('Held-out per-component force RMSE (N):', np.sqrt(np.mean(fc ** 2)))
    print('Held-out per-component torque RMSE (Nm):', np.sqrt(np.mean(tc ** 2)))
    if not args.csv:
        # 模拟数据有真值。相对旋转的迹给出角度，裁剪消除浮点越界。
        angle = np.degrees(np.arccos(np.clip((np.trace(R @ R_true.T) - 1) / 2, -1, 1)))
        print('Rotation error (deg):', angle)
        print('COM error (mm):', 1000 * np.linalg.norm(r - r_true))
        # 这些阈值用于当前模拟的自检，真实硬件验收需要实测基准。
        assert angle < 0.2
        assert abs(np.linalg.norm(h) / 9.81 - 2.0) < 0.01
        assert np.linalg.norm(r - r_true) < 0.001
        assert np.sqrt(np.mean(fc ** 2)) < 0.05
        print('Synthetic validation: PASS (not a hardware accuracy guarantee).')


if __name__ == '__main__':
    main()
