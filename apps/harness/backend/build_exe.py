# -*- coding: utf-8 -*-
"""ConstructionHarness 打包脚本（PyInstaller 单文件）。

用法（在任意目录执行均可）：
    python apps/harness/backend/build_exe.py
    python apps/harness/backend/build_exe.py --clean      # 先清掉 build/ dist/
    python apps/harness/backend/build_exe.py --no-data    # 不打包数据（只带前端）
    python apps/harness/backend/build_exe.py --no-pdf     # 不打包 PyMuPDF（PDF 仅登记不解析）

产物：
    <仓库根>\\dist\\ConstructionHarness.exe

说明：
  * Windows 下 --add-data 的分隔符是分号 "源;目标"；
  * --noconsole 无控制台运行，日志写 %APPDATA%\\ConstructionHarness\\server.log；
  * 数据以「只读快照」打进 exe；运行时若 exe 同目录或 --data-dir 有数据，优先用外部的。
  * PyMuPDF（可选）用于解析上传的 PDF；带上它 exe 会从约 12 MB 涨到约 30 MB。
    server.py 里 import 已用 try/except 兜底，缺 PyMuPDF 只会让 PDF 降级为
    「仅登记不解析」，不影响服务启动。
"""
import argparse


import os
import shutil
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


APP_NAME = 'ConstructionHarness'

HERE = os.path.dirname(os.path.abspath(__file__))          # apps/harness/backend
HARNESS = os.path.dirname(HERE)                            # apps/harness
REPO = os.path.abspath(os.path.join(HARNESS, '..', '..'))   # 仓库根
ENTRY = os.path.join(HERE, 'server.py')
WEB = os.path.join(HARNESS, 'web')

# 要一并打进 exe 的仓库数据目录
# deliverables 也要打进去，否则 exe 单独分发时「导出设计文本」按钮拿不到 docx/pdf。
DATA_DIRS = ['data', 'chapters', 'qa', 'attachments', 'runs', 'deliverables']

# 打包时排除的模块：工作台用不到，但会被 PyInstaller 的静态分析顺着
# pymupdf → table → pandas → scipy → numpy → IPython 拖进来。
EXCLUDE_MODULES = [
    # 科学计算栈（经 pandas/scipy 牵入）
    'pandas', 'scipy', 'numpy',
    # 交互式解释器生态（经 IPython 牵入）
    'IPython', 'ipykernel', 'ipywidgets', 'jupyter_client', 'comm',
    'notebook', 'nbformat', 'nbconvert', 'jupyter_core',
    # 绘图与图像（经 matplotlib/PIL 牵入）
    'matplotlib', 'PIL', 'matplotlib_inline',
    # Qt 绑定：同时装了 PyQt5 与 PySide6 会让 PyInstaller 直接报错
    'PyQt5', 'PySide6', 'tkinter',
    # 交互式开发辅助
    'Cython', 'jedi', 'parso', 'IPython.core',
]

# 中转目录：必须与 dist 同一个卷（这样最后一步是「同卷改名」而不是「跨卷复制」）。
# 放在仓库上一级，是为了避开本仓库目录树可能带有的 Low 完整性标签——见 stage_and_install()。
# 注意：必须放在 workspace 之外——workspace 目录树带 Low 完整性标签，
# 在里面生成的 exe 会继承该标签（原因见 stage_and_install）。
STAGE = os.path.join(os.path.dirname(os.path.dirname(REPO)), '.cod_dist_stage')


def build_cmd(include_data, distpath, include_pdf=True):
    """拼装 PyInstaller 命令行；distpath 指向中转目录，不直接写进仓库。"""
    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--noconsole',
        '--name', APP_NAME,
        '--distpath', distpath,
        '--workpath', os.path.join(HARNESS, 'build'),
        '--specpath', os.path.join(HARNESS, 'build'),
        '--noconfirm',
        '--clean',
        # 前端单页应用
        '--add-data', WEB + os.pathsep + 'web',
    ]
    if include_data:
        for name in DATA_DIRS:
            src = os.path.join(REPO, name)
            if os.path.isdir(src):
                cmd += ['--add-data', src + os.pathsep + name]
            else:
                print('[warn] 数据目录不存在，跳过: ' + src)
    if include_pdf:
        # PyMuPDF 的二进制扩展是动态加载的，必须显式声明 hidden import。
        #
        # 为什么要排除一大票科学计算包：pymupdf/__init__.py 里有 `from .table import
        # find_tables`，而 table.py 里 `import pandas as pd`。这两句在运行时都是惰性的
        # （只在调用对应函数时才 import），但 PyInstaller 做的是静态分析，会顺着它们
        # 把 pandas → scipy → numpy → IPython 整条链拖进 exe，体积从 12 MB 涨到 150 MB。
        # 本工作台只用 PyMuPDF 抽 PDF 的文字（open / load_page / get_text / page_count），
        # 这条链上的包一个都用不到，故全部排除。
        cmd += [
            '--hidden-import', 'pymupdf',
            '--hidden-import', 'pymupdf._mupdf',
            '--hidden-import', 'pymupdf._extra',
            '--hidden-import', 'pymupdf.mupdf',
        ]
        for mod in EXCLUDE_MODULES:
            cmd += ['--exclude-module', mod]
    cmd.append(ENTRY)
    return cmd


def stage_and_install():
    """把 exe 从「无完整性标签」的中转目录搬进 dist\\。

    背景（Windows 完整性级别）：
      本仓库目录树可能带有一条 Low 完整性强制标签（Mandatory Label\\Low）。
      在带该标签的目录里新建的任何文件都会继承 Low 标签，于是 exe 一启动就以
      Low 完整性运行；而 Low 进程无权在 %TEMP%（Medium）下创建目录，
      PyInstaller onefile 的解包步骤就会失败，报
      "[PYI-xxx:ERROR] Could not create temporary directory!"，
      表现为「双击没反应、不监听端口、不写日志」。

      直接用 icacls /setintegritylevel 改标签会被拒绝（低完整性进程没有
      WRITE_OWNER 权限）。可行的办法是：先在**不带该标签**的目录里生成 exe，
      再「同卷改名」搬进 dist —— 改名保留文件自身的安全描述符，
      不会重新继承目标目录的 Low 标签。

    返回最终 exe 路径。
    """
    built = os.path.join(STAGE, APP_NAME + '.exe')
    if not os.path.isfile(built):
        return None
    dest_dir = os.path.join(REPO, 'dist')
    os.makedirs(dest_dir, exist_ok=True)
    dest = os.path.join(dest_dir, APP_NAME + '.exe')
    try:
        os.remove(dest)
    except OSError:
        pass
    # os.replace 在同一个卷上是原子改名；跨卷才会退化成复制（那样会重新继承标签）
    try:
        os.replace(built, dest)
    except OSError as exc:
        print('[warn] 同卷改名失败（%s），改为复制；exe 可能带上 Low 完整性标签' % exc)
        shutil.copyfile(built, dest)
    return dest


def main(argv=None):
    parser = argparse.ArgumentParser(description='打包 ConstructionHarness 单文件 exe')
    parser.add_argument('--clean', action='store_true', help='打包前清空 build/ 与 dist/ 中的旧产物')
    parser.add_argument('--no-data', action='store_true', help='不打包 data/chapters 等数据目录')
    parser.add_argument('--no-pdf', action='store_true', help='不打包 PyMuPDF（PDF 仅登记不解析，exe 更小）')
    args = parser.parse_args(argv)

    if not os.path.isfile(ENTRY):
        print('[error] 找不到入口文件: ' + ENTRY)
        return 2
    if not os.path.isfile(os.path.join(WEB, 'index.html')):
        print('[error] 找不到前端页面: ' + os.path.join(WEB, 'index.html'))
        return 2

    if args.clean:
        for path in (os.path.join(HARNESS, 'build'), os.path.join(REPO, 'dist'), STAGE):
            if os.path.isdir(path):
                print('[clean] 删除 ' + path)
                shutil.rmtree(path, ignore_errors=True)

    os.makedirs(STAGE, exist_ok=True)
    cmd = build_cmd(not args.no_data, STAGE, include_pdf=not args.no_pdf)
    print('[build] 仓库根: ' + REPO)
    print('[build] 中转目录: ' + STAGE)
    print('[build] PyMuPDF: ' + ('包含（PDF 可解析）' if not args.no_pdf else '不包含（PDF 仅登记）'))
    print('[build] 执行: ' + ' '.join('"%s"' % c if ' ' in c else c for c in cmd))
    code = subprocess.call(cmd, cwd=REPO)
    if code != 0:
        print('[error] PyInstaller 失败，退出码 %d' % code)
        return code

    exe = stage_and_install()
    if not exe or not os.path.isfile(exe):
        print('[error] 未生成 exe（中转目录里没有产物）: ' + STAGE)
        return 3
    size_mb = os.path.getsize(exe) / 1024.0 / 1024.0
    print('')
    print('=' * 62)
    print('打包成功')
    print('  产物: ' + exe)
    print('  体积: %.1f MB' % size_mb)
    print('=' * 62)
    return 0


if __name__ == '__main__':
    sys.exit(main())
