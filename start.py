#!/usr/bin/env python3
"""
SB Monitor Dashboard 启动脚本
自动检测并使用虚拟环境中的Python
"""
import sys
import subprocess
from pathlib import Path

def main():
    print("SB Monitor Dashboard 启动中...")
    print("=" * 60)

    # 获取项目根目录
    project_root = Path(__file__).parent
    venv_python = None

    # 查找虚拟环境
    if sys.platform == "win32":
        possible_paths = [
            project_root / ".venv" / "Scripts" / "python.exe",
        ]
    else:
        possible_paths = [
            project_root / ".venv" / "bin" / "python",
        ]

    for path in possible_paths:
        if path.exists():
            venv_python = str(path)
            print(f"✓ 找到虚拟环境: {venv_python}")
            break

    if not venv_python:
        print("✗ 错误: 找不到虚拟环境！")
        print("\n请先创建虚拟环境:")
        print("  python -m venv .venv")
        print("\n然后安装依赖:")
        print("  .venv/Scripts/pip install Flask pandas openpyxl plotly numpy")
        sys.exit(1)

    # 启动Flask应用
    app_path = project_root / "app.py"
    print(f"✓ 启动应用: {app_path}")
    print(f"✓ 访问地址: http://localhost:5001")
    print("=" * 60)
    print()

    try:
        subprocess.run([venv_python, str(app_path)], check=True)
    except KeyboardInterrupt:
        print("\n应用已停止")
    except subprocess.CalledProcessError as e:
        print(f"\n错误: 应用启动失败 (退出码: {e.returncode})")
        sys.exit(1)

if __name__ == "__main__":
    main()
