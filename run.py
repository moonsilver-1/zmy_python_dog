"""MoodPaws 启动入口（兼作 PyInstaller 打包入口脚本）。

开发运行：python run.py
打包入口：pyinstaller MoodPaws.spec（spec 里指向本文件）
"""

from moodpaws.app import main

if __name__ == "__main__":
    main()
