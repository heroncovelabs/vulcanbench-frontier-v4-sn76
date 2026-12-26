import pytest

from packaging.licenses import (
    InvalidLicenseExpression,
    canonicalize_license_expression,
)


@pytest.mark.parametrize(
    "expression",
    [
        "LicenseRef-Foo+",
        "MIT OR LicenseRef-Foo+",
        "MIT AND LicenseRef-B+",
        "LicenseRef-Foo+ OR MIT",
        "(LicenseRef-Foo+)",
        "licenseref-foo+",
        "LicenseRef-Foo++",
    ],
)
def test_suffixed_licenseref_is_invalid(expression):
    with pytest.raises(InvalidLicenseExpression):
        canonicalize_license_expression(expression)


def test_suffixed_licenseref_does_not_leak_keyerror():
    try:
        canonicalize_license_expression("MIT OR LicenseRef-Foo+")
    except KeyError:  # pragma: no cover - regression guard
        raise AssertionError("KeyError leaked")
    except InvalidLicenseExpression:
        pass


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("LicenseRef-Foo", "LicenseRef-Foo"),
        ("licenseref-foo", "LicenseRef-foo"),
        ("LicenseRef-Foo OR MIT", "LicenseRef-Foo OR MIT"),
        ("MIT OR LicenseRef-Foo", "MIT OR LicenseRef-Foo"),
        ("MIT+", "MIT+"),
        ("mit+", "MIT+"),
        ("MIT OR Apache-2.0", "MIT OR Apache-2.0"),
        ("mit", "MIT"),
    ],
)
def test_valid_expressions_unaffected(expression, expected):
    assert canonicalize_license_expression(expression) == expected


@pytest.mark.parametrize("expression", ["Bogus-1.0", "Bogus-1.0+", "MIT OR Bogus-1.0"])
def test_unknown_license_is_invalid(expression):
    with pytest.raises(InvalidLicenseExpression):
        canonicalize_license_expression(expression)


def test_invalid_licenseref_characters_rejected():
    with pytest.raises(InvalidLicenseExpression):
        canonicalize_license_expression("LicenseRef-Foo_Bar")
