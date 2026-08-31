from pathlib import Path

from benchcomposer.api import create_application
from benchcomposer.config.loader import load_settings


# 无论示例放在项目根目录还是 docs/，都向上查找项目根目录。
root = next(
    (
        candidate
        for candidate in Path(__file__).resolve().parents
        if (candidate / "pyproject.toml").is_file()
        and (candidate / "config").is_dir()
    ),
    None,
)
if root is None:
    raise RuntimeError("找不到 BenchComposer 项目根目录")

# 1. 读取 config/ 下的编译器、设备、指标等配置
settings = load_settings(root / "config")

# 2. 创建应用入口
app = create_application(settings)

# 3. 从配置读取多模块参数，生成源码并编译。
result = app.build_from_config(root / "config" / "benchmarks" / "multi_module.toml")

print("源码：", result.binary.source.source_path)
print("可执行文件：", result.binary.binary_path)
print("编译命令：", " ".join(result.binary.compile_command))
