# PyInstaller配置文件
# 用于将Flask + Vue 3应用打包成exe

import os
import sys
from pathlib import Path

block_cipher = None

# 使用当前工作目录作为应用根目录
basedir = os.getcwd()

# 前端构建目录
frontend_dist = os.path.join(basedir, 'frontend', 'dist')

# 配置文件和模板
config_files = []

# 收集前端静态文件
static_files = []
if os.path.exists(frontend_dist):
    for root, dirs, files in os.walk(frontend_dist):
        for file in files:
            src_path = os.path.join(root, file)
            dest_path = os.path.relpath(src_path, frontend_dist)
            static_files.append((src_path, dest_path))

# 应用名称
app_name = 'ComfyUIBatchGenerator'

# 入口文件
entry_point = os.path.join(basedir, 'run.py')

# 数据文件配置
datas = [
    (frontend_dist, 'frontend/dist'),
    ('output', 'output'),  # 输出目录
]

# 隐藏导入的模块，确保所有依赖都被包含
hiddenimports = [
    'flask',
    'requests',
    'sqlalchemy',
    'sqlalchemy.ext.declarative',
    'sqlalchemy.orm',
    'sqlalchemy.pool',
    'sqlite3',
    'threading',
    'time',
    'os',
    'sys',
    'json',
    'logging',
]

# 创建Analysis对象
analysis = Analysis(
    [entry_point],
    pathex=[basedir],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# 创建PYZ对象
pyz = PYZ(analysis.pure, analysis.zipped_data, cipher=block_cipher)

# 创建EXE对象
executable = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.zipfiles,
    analysis.datas,
    [],
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # 设置为True可以看到控制台输出，便于调试
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以添加图标文件，如 'icon.ico'
)
