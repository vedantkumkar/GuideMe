# Build from the repository root with PyInstaller.
from pathlib import Path

root = Path(SPECPATH).resolve().parent
analysis = Analysis([str(root / "guideme" / "__main__.py")], pathex=[str(root)])
pyz = PYZ(analysis.pure)
exe = EXE(pyz, analysis.scripts, exclude_binaries=True, name="GuideMe", console=False, upx=False)
bundle = COLLECT(exe, analysis.binaries, analysis.datas, name="GuideMe", upx=False)
