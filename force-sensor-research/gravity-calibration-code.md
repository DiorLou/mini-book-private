# 附录：重力标定 Python 示例

这份 NumPy 示例配合[重力标定正文](gravity-calibration.md)阅读。中文注释贴在关键操作旁，解释数据形状、坐标方向、解法和限制。

安装依赖后，在脚本所在目录运行模拟。已有符合要求的静态数据时，使用第二条运行命令。

```powershell
python -m pip install numpy
python force_calibration_example.py
python force_calibration_example.py --csv measurements.csv
```

CSV 每行对应一组停稳、无接触的姿态和已去零偏的读数。力用 N，力矩用 N·m，后九列按行保存法兰到机器人底座的旋转矩阵。

```csv
fx,fy,fz,tx,ty,tz,b00,b01,b02,b10,b11,b12,b20,b21,b22
```

[下载带注释的 Python 脚本](./force_calibration_example.py)

## 用已有的旋转和重力求重心

完整标定流程会调用 `estimate_center_of_mass`。如果已经用交替最小二乘得到 `best`，也可以单独调用它。传入的 `torques[i]` 是与 `B[i]` 同一姿态的去零偏三轴力矩。

```python
from force_calibration_example import estimate_center_of_mass

_, R, h, _ = best
r_flange, r_sensor, torque_rmse = estimate_center_of_mass(B, torques, R, h)

print("重心位置（沿传感器轴，mm）", r_sensor * 1000)
print("重心位置（沿法兰轴，mm）", r_flange * 1000)
print("力矩拟合 RMSE（N·m）", torque_rmse)
```

函数先在传感器坐标系拟合力矩并求出 `r_sensor`，再用 `R @ r_sensor` 得到 `r_flange`。两个位置都以传感器原点为起点。力矩拟合 RMSE 用于检查参与求解的姿态。对新姿态的补偿效果由脚本的留出验证报告。

## 完整脚本

```{literalinclude} force_calibration_example.py
:language: python
```
