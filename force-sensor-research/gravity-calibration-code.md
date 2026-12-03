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

```{literalinclude} force_calibration_example.py
:language: python
```
