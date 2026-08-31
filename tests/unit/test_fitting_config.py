from pathlib import Path

from benchcomposer.fitting.config import load_fitting_settings


def test_migrated_fitting_config_loads_two_real_targets():
    root = Path(__file__).resolve().parents[2]
    settings = load_fitting_settings(root / "config" / "fitting.toml")
    assert set(settings.targets) == {
        "gromacs_stmv_28m_np1",
        "nbnxm_mini_gromacs_100_44908620_29939080_44908656_14969540",
    }
    assert settings.targets["gromacs_stmv_28m_np1"].total_instructions == 11008347933
    assert settings.config.raw_vector_metrics is None
    assert settings.config.search.objective_mode == "f15"
    assert settings.config.search.max_templates == 20
    assert settings.config.search.gate_tolerance == 0.15
