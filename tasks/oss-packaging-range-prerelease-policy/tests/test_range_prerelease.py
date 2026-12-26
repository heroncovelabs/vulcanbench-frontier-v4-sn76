"""Pre-release policy of ``VersionRange.union`` results that cover every version."""

from __future__ import annotations

import pytest

from packaging.ranges import VersionRange
from packaging.specifiers import SpecifierSet

CANDIDATES = ["0.9", "1.0", "2.0b1", "3.0.dev1"]


def autodetect_pre() -> VersionRange:
    """A range whose specifier autodetects pre-releases as included."""
    return SpecifierSet(">=1.0a1").to_range()


def universal() -> VersionRange:
    """The universal range built from an empty specifier set."""
    return SpecifierSet("").to_range()


@pytest.mark.parametrize(
    "make_full",
    [universal, VersionRange.full],
    ids=["empty-specifier", "full"],
)
@pytest.mark.parametrize("reverse", [False, True], ids=["pre-first", "full-first"])
def test_union_with_full_keeps_autodetected_prereleases(make_full, reverse):
    pre, full = autodetect_pre(), make_full()
    result = full.union(pre) if reverse else pre.union(full)

    assert result == VersionRange.full(prereleases=None).union(pre)
    assert result.complement().is_empty
    assert result._prereleases is True
    assert result._prereleases_configured is None
    assert list(result.filter(CANDIDATES)) == CANDIDATES
    assert "2.0b1" in result


def test_union_operator_keeps_autodetected_prereleases():
    result = autodetect_pre() | universal()
    assert result._prereleases is True
    assert list(result.filter(CANDIDATES)) == CANDIDATES


def test_union_of_complements_collapsing_to_full_keeps_policy():
    pre = SpecifierSet(">=1.0a1").to_range()
    result = pre.union(pre.complement()).union(universal())
    assert result._prereleases is True
    assert list(result.filter(CANDIDATES)) == CANDIDATES


def test_union_of_many_ranges_keeps_policy():
    result = (
        SpecifierSet("<1.0").to_range()
        | SpecifierSet(">=2.0b1").to_range()
        | universal()
    )
    assert result._prereleases is True
    assert list(result.filter(CANDIDATES)) == CANDIDATES


def test_union_with_literal_collapsing_to_full_keeps_policy():
    literal = SpecifierSet("===wat").to_range()
    result = autodetect_pre() | literal | universal()
    assert result._prereleases is True
    assert "wat" in result
    assert list(result.filter(CANDIDATES)) == CANDIDATES


def test_union_without_prerelease_policy_stays_default_full():
    result = SpecifierSet(">=1.0").to_range() | universal()
    assert result == VersionRange.full()
    assert result._prereleases is None
    assert list(result.filter(CANDIDATES)) == ["0.9", "1.0"]


def test_full_union_full_is_full():
    assert VersionRange.full() | VersionRange.full() == VersionRange.full()


@pytest.mark.parametrize("policy", [True, False])
def test_union_with_explicit_policy_survives(policy):
    left = SpecifierSet(">=1.0", prereleases=policy).to_range()
    right = SpecifierSet("", prereleases=policy).to_range()
    result = left | right
    assert result._prereleases is policy
    assert result._prereleases_configured is policy
    assert ("2.0b1" in result) is policy


def test_full_union_result_differs_from_default_full_by_policy():
    result = autodetect_pre() | universal()
    assert result != VersionRange.full()
    assert result == VersionRange.full() | autodetect_pre()


def test_union_not_covering_everything_keeps_policy():
    result = autodetect_pre() | SpecifierSet("<0.5").to_range()
    assert result._prereleases is True
    assert list(result.filter(CANDIDATES)) == ["1.0", "2.0b1", "3.0.dev1"]


def test_union_with_mismatched_configured_policy_raises():
    with pytest.raises(ValueError, match="pre-release policies"):
        autodetect_pre() | VersionRange.full(prereleases=False)
