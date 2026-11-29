"""兼容旧入口：当前相册始终按用户的文件夹分类生成。"""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name("build_collection.py")), run_name="__main__")
