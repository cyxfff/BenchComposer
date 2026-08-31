from pathlib import Path

from benchcomposer.config.models import MetricProfile
from benchcomposer.domain.artifacts import RawRunArtifact
from benchcomposer.domain.metrics import aggregate_rounds, calculate_derived_metrics
from benchcomposer.infrastructure.parsing.perf_stat import parse_perf_stat_group
from benchcomposer.infrastructure.parsing.run_log import CombinedRunLogParser


PROFILE = MetricProfile(
    "fixture_metrics",
    ("instructions:u", "br_retired:u", "l1i_cache:u"),
    (("instructions:u", "br_retired:u"), ("instructions:u", "l1i_cache:u")),
    {
        "instructions:u": "instructions:u",
        "br_retired:u": "br_retired:u",
        "l1i_cache:u": "l1i_cache:u",
    },
    "instructions:u",
)


def test_perf_parser_not_counted_and_thousand_separators():
    result = parse_perf_stat_group(
        "1,234 instructions:u\n<not counted> br_retired:u\n",
        ("instructions:u", "br_retired:u"),
    )
    assert result == {"instructions:u": 1234, "br_retired:u": None}


def test_combined_log_parser_normalizes_groups_and_rounds():
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "combined_perf.log"
    raw = RawRunArtifact("00000000-0000-4000-8000-000000000000", "fixture_bench", fixture.parent, fixture, 0, 2.0)
    parsed = CombinedRunLogParser().parse(raw, PROFILE)
    assert parsed.rounds[0].normalized_raw_counts == {
        "instructions:u": 100,
        "br_retired:u": 10,
        "l1i_cache:u": 40,
    }
    assert parsed.rounds[1].normalized_raw_counts["l1i_cache:u"] == 44
    aggregate = aggregate_rounds(tuple(item.normalized_raw_counts for item in parsed.rounds), PROFILE.canonical_events)
    assert aggregate == {"instructions:u": 101, "br_retired:u": 11, "l1i_cache:u": 42}
    derived = calculate_derived_metrics(aggregate)
    assert derived["br_retired_mpki"] == 11 / 101 * 1000

