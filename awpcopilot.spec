# awpcopilot.spec
from PyInstaller.utils.hooks import collect_submodules, collect_data_files
from pathlib import Path

packages_with_dynamic_imports = [
    "awpcopilot.workflows.stages",
    "chromadb",
    "tiktoken",
    "tiktoken_ext",
]

hiddenimports = []
for pkg in packages_with_dynamic_imports:
    hiddenimports += collect_submodules(pkg)

datas = collect_data_files("awpcopilot", includes=["icons/*"])
datas += collect_data_files("tiktoken")
datas += collect_data_files("chromadb")
datas += [(str(Path(".") / ".env"), ".")]

a = Analysis(
    ["awpcopilot/awpcopilot_launcher.py"],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    noarchive=False,
)

pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    name="awpcopilot",
    icon="awpcopilot/icons/awp.icns",
    console=False,          # kein Terminalfenster
)

app = BUNDLE(
    exe,
    name="AWPCopilot.app",
    icon="awpcopilot/icons/awp.icns",
    info_plist={
        "CFBundleName": "AWPCopilot",
        "CFBundleDisplayName": "AWPCopilot",
        "CFBundleIdentifier": "com.example.awpcopilot",
        "CFBundleVersion": "0.1.0",
        "CFBundleShortVersionString": "0.1.0",
    },
)