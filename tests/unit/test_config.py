from pathlib import Path

import pytest

from benchcomposer.config.benchmark_loader import load_benchmark_build_definition
from benchcomposer.config.loader import load_settings
from benchcomposer.config.models import HdcTargetProfile
from benchcomposer.domain.data import PageStridePointerChainSpec, RandomPointerChainSpec
from benchcomposer.domain.errors import ConfigError


def test_repository_config_loads():
    root = Path(__file__).resolve().parents[2]
    settings = load_settings(root / "config")
    assert settings.project_root == root
    assert settings.artifact_root == root / "artifacts"
    assert settings.toolchains["ohos_clang"].target == "aarch64-linux-ohos"
    assert isinstance(settings.targets["ohos_device"], HdcTargetProfile)
    assert settings.metrics["ohos_frontend"].normalize_to_event == "instructions:u"


def test_multi_module_build_config_loads_typed_defaults():
    root = Path(__file__).resolve().parents[2]
    definition = load_benchmark_build_definition(root / "config" / "benchmarks" / "multi_module.toml")
    assert definition.toolchain_profile_id == "ohos_clang"
    assert definition.output_subdir == Path("multi_module")
    assert definition.force_rebuild is False
    assert len(definition.benchmark.modules) == 3
    assert definition.benchmark.modules[0].repeat_count == 1
    assert isinstance(definition.benchmark.modules[1].data, RandomPointerChainSpec)
    assert isinstance(definition.benchmark.modules[2].data, PageStridePointerChainSpec)


@pytest.mark.parametrize(
    ("filename", "module_count"),
    (
        ("instruction_families.toml", 4),
        ("data_families.toml", 5),
        ("multi_module.toml", 3),
    ),
)
def test_all_documented_build_configs_load(filename, module_count):
    root = Path(__file__).resolve().parents[2]
    definition = load_benchmark_build_definition(root / "config" / "benchmarks" / filename)
    assert len(definition.benchmark.modules) == module_count


def test_missing_build_config_has_config_error(tmp_path):
    path = tmp_path / "missing.toml"
    with pytest.raises(ConfigError, match="could not read TOML"):
        load_benchmark_build_definition(path)


def test_build_config_rejects_removed_fusion_field(tmp_path):
    path = tmp_path / "invalid.toml"
    path.write_text(
        """schema_version = 1
[build]
toolchain_profile_id = "ohos_clang"
[benchmark]
benchmark_id = "invalid"
[[benchmark.modules]]
instance_id = "m0"
template_id = "hot"
fusion = { loads_per_unit = 2 }
[benchmark.modules.instruction]
family = "hot_loop"
size_bytes = 64
""",
        encoding="utf-8",
    )
    with pytest.raises(ConfigError, match="extra=.*fusion"):
        load_benchmark_build_definition(path)
