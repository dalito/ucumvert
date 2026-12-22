from decimal import Decimal
from pathlib import Path

import pytest
from lark import LarkError
from pint import DimensionalityError, UnitRegistry
from pint.util import UnitsContainer
from test_parser import ucum_examples_valid

from ucumvert import (
    NoUcumCodeError,
    PintUcumRegistry,
    UcumToPintStrTransformer,
    UcumToPintTransformer,
    ucum_preprocessor,
)
from ucumvert.parser import InvalidUcumError, parse_ucum
from ucumvert.ucum_pint import (
    EXACT_UCUM_EQUIVALENTS,
    find_ucum_codes_that_need_mapping,
)
from ucumvert.xml_util import (
    get_base_units,
    get_metric_units,
    get_non_metric_units,
    get_units_with_full_definition,
)


def get_unit_atoms():
    """List of all case-sensitive defined UCUM units in ucum-essence.xml"""
    return get_metric_units() + get_non_metric_units()


def test_find_ucum_codes_that_need_mapping():
    mappings = find_ucum_codes_that_need_mapping(existing_mappings={})
    assert len(mappings["prefixes"]) == 0
    assert len(mappings["metric"]) == 12  # noqa: PLR2004
    assert len(mappings["non-metric"]) == 33  # noqa: PLR2004


def test_ucum_to_pint(ucum_parser, ureg_std):
    expected_quantity = ureg_std("kilogram")
    parsed_data = ucum_parser.parse("kg")
    result = UcumToPintTransformer(ureg=ureg_std).transform(parsed_data)
    assert result == expected_quantity


@pytest.mark.parametrize(
    "ucum_code",
    ucum_examples_valid.values(),
    ids=[" ".join(kv) for kv in ucum_examples_valid.items()],
)
def test_ucum_to_pint_official_examples(ucum_parser, transform_ucum_pint, ucum_code):
    if ucum_code == "[pH]":
        # TODO create pint issue
        pytest.skip("[pH] = pH_value is not defined in pint due to an issue.")
    parsed_data = ucum_parser.parse(ucum_code)
    transform_ucum_pint(parsed_data)


@pytest.mark.parametrize(
    "ucum_code",
    ucum_examples_valid.values(),
    ids=[" ".join(kv) for kv in ucum_examples_valid.items()],
)
def test_ucum_to_str_official_examples(ucum_parser, transform_ucum_str, ucum_code):
    if ucum_code == "[pH]":
        # TODO create pint issue
        pytest.skip("[pH] = pH_value is not defined in pint due to an issue.")
    parsed_data = ucum_parser.parse(ucum_code)
    transform_ucum_str(parsed_data)


@pytest.mark.parametrize("unit_atom", get_unit_atoms())
def test_ucum_all_unit_atoms_pint(ucum_parser, transform_ucum_pint, unit_atom):
    if unit_atom == "[pH]":
        # TODO create pint issue
        pytest.skip("[pH] = pH_value is not defined in pint due to an issue.")
    parsed_atom = ucum_parser.parse(unit_atom)
    transform_ucum_pint(parsed_atom)


def test_ucum_to_pint_vs_str(ucum_parser, ureg_ucumvert):
    parsed_data = ucum_parser.parse("m/s2.kg")
    expected_quantity = UcumToPintTransformer().transform(parsed_data)
    result_str = UcumToPintStrTransformer().transform(parsed_data)
    assert result_str == "((((m) / (s)**2) * (kg)))"
    assert expected_quantity == ureg_ucumvert("m/s**2 * kg")
    assert ureg_ucumvert(result_str) == expected_quantity


@pytest.mark.parametrize("unit_atom", get_unit_atoms())
def test_ucum_all_unit_atoms_pint_vs_str(
    ucum_parser, transform_ucum_pint, transform_ucum_str, ureg_ucumvert, unit_atom
):
    if unit_atom == "[pH]":
        # TODO create pint issue
        pytest.skip("[pH] = pH_value is not defined in pint due to an issue.")
    parsed_atom = ucum_parser.parse(unit_atom)
    expected_quantity = transform_ucum_pint(parsed_atom)
    result_str = transform_ucum_str(parsed_atom)
    assert ureg_ucumvert(result_str) == expected_quantity


@pytest.mark.parametrize(
    ("ucum_code", "equivalent"),
    [
        ("/s", "s-1"),
        ("/s.m", "m/s"),
        ("/s/m", "s-1.m-1"),
        ("/[pi].A/m", "A/m/[pi]"),  # definition of Oe
        ("/(s.m)", "s-1.m-1"),
        ("/{tot}.m", "m"),
    ],
)
def test_leading_solidus_inverts_the_next_component_issue98(
    pint_ucum_registry, transform_ucum_str, ucum_code, equivalent
):
    expected = pint_ucum_registry.from_ucum(equivalent)
    assert pint_ucum_registry.from_ucum(ucum_code) == expected
    assert pint_ucum_registry(transform_ucum_str(parse_ucum(ucum_code))) == expected


def test_ucum_preprocessor():
    # Don't use ureg_ucumvert from fixture here, because we want to modify it.
    defdir = Path(__file__).resolve().parents[1] / "src" / "ucumvert"
    ureg_ucumvert = UnitRegistry()
    ureg_ucumvert.load_definitions(defdir / "pint_ucum_defs.txt")
    expected = ureg_ucumvert("m*kg")
    ureg_ucumvert.preprocessors.append(ucum_preprocessor)
    assert ureg_ucumvert("m.kg") == expected
    with pytest.raises(LarkError):
        ureg_ucumvert("degC")


def test_ucum_unitregistry():
    ureg = PintUcumRegistry()
    assert ureg.from_ucum("m.kg") == ureg("m*kg")
    assert ureg.from_ucum("Cel") == ureg("degC")


def test_prefix_with_unit_that_is_also_a_prefix_issue24(ucum_parser, ureg_ucumvert):
    parsed_data = ucum_parser.parse("m[IU]/L")

    expected_quantity = ureg_ucumvert("milliinternational_unit/liter")
    assert expected_quantity == UcumToPintTransformer().transform(parsed_data)
    assert expected_quantity == 10**-3 * ureg_ucumvert("IU/L")

    result_str = UcumToPintStrTransformer().transform(parsed_data)
    assert ureg_ucumvert(result_str) == expected_quantity


@pytest.mark.parametrize(
    ("ucum_code", "pint_str"),
    [("[in_i]", "((in_i))"), ("m[IU]", "((mIU))")],
)
def test_bracketed_atom_reaches_pint_without_brackets_issue82(
    ucum_parser, ucum_code, pint_str
):
    # pint >= 0.26.2 rejects "[" and "]" as unknown operators
    parsed_data = ucum_parser.parse(ucum_code)
    assert UcumToPintStrTransformer().transform(parsed_data) == pint_str


@pytest.mark.parametrize("ucum_code", ["{rbc}", "({rbc})"])
def test_annotation_alone_is_unity_issue85(
    ucum_parser, transform_ucum_pint, transform_ucum_str, ureg_ucumvert, ucum_code
):
    parsed_data = ucum_parser.parse(ucum_code)
    unity = ureg_ucumvert.Quantity(1)
    assert transform_ucum_pint(parsed_data) == unity
    assert ureg_ucumvert(transform_ucum_str(parsed_data)) == unity


@pytest.mark.parametrize(
    ("ucum_code", "pint_name"),
    [
        ("dB", "decibel"),  # deci + bel, not deci + byte
        ("hbar", "hectobar"),  # hecto + bar, not the reduced Planck constant
    ],
)
def test_prefixed_code_is_not_another_pint_unit(
    transform_ucum_pint, transform_ucum_str, ureg_ucumvert, ucum_code, pint_name
):
    parsed_data = parse_ucum(ucum_code)
    result = transform_ucum_pint(parsed_data)
    assert str(result.units) == pint_name
    assert ureg_ucumvert(transform_ucum_str(parsed_data)) == result


# UCUM decibel atoms (metric prefix "d" + special "levels" unit) with the
# pint unit they map to and a (reference unit, expected linear value) pair.
# Power-level units (W, kW) use UCUM's "lg": 1 dB means factor 10**(1/10).
# Field-level units (V, SPL, ...) use "2lg": 1 dB means factor 10**(1/20).
decibel_atoms = {
    "dB[W]": ("decibelwatt", "W", 10 ** (1 / 10)),
    "dB[kW]": ("decibel_kilowatt", "W", 1000 * 10 ** (1 / 10)),
    "dB[V]": ("decibel_volt", "V", 10 ** (1 / 20)),
    "dB[mV]": ("decibel_millivolt", "V", 1e-3 * 10 ** (1 / 20)),
    "dB[uV]": ("decibel_microvolt", "V", 1e-6 * 10 ** (1 / 20)),
    "dB[10.nV]": ("decibel_10nanovolt", "V", 10e-9 * 10 ** (1 / 20)),
    "dB[SPL]": ("decibel_spl", "Pa", 20e-6 * 10 ** (1 / 20)),
}


@pytest.mark.parametrize(
    ("ucum_code", "expected"),
    decibel_atoms.items(),
    ids=list(decibel_atoms),
)
def test_decibel_reference_units_issue62(
    ucum_parser, transform_ucum_pint, ucum_code, expected
):
    pint_name, ref_unit, expected_value = expected
    result = transform_ucum_pint(ucum_parser.parse(ucum_code))
    assert str(result.units) == pint_name
    assert result.to(ref_unit).magnitude == pytest.approx(expected_value)


@pytest.mark.parametrize(
    ("ucum_code", "ref_unit", "expected_value"),
    [
        # power level "lg": 1 bel means factor 10**1 over the reference
        ("B[W]", "W", 10),
        # field level "2lg": 1 bel means factor 10**(1/2) over the reference
        ("B[V]", "V", 10 ** (1 / 2)),
    ],
)
def test_bel_reference_units_are_true_bels_issue62(
    ucum_parser, transform_ucum_pint, ucum_code, ref_unit, expected_value
):
    # Without prefix these are *bels*, not decibels: a logarithmic value of 1
    # means factor 10 (power) or 10**(1/2) (field) over the reference, not the
    # 10**(1/10) / 10**(1/20) of the decibel forms.
    result = transform_ucum_pint(ucum_parser.parse(ucum_code))
    assert result.to(ref_unit).magnitude == pytest.approx(expected_value)


def test_decibel_str_transformer_matches_pint_issue62(
    ucum_parser, transform_ucum_pint, transform_ucum_str, ureg_ucumvert
):
    for ucum_code in ["dB", *decibel_atoms]:
        parsed_data = ucum_parser.parse(ucum_code)
        expected_quantity = transform_ucum_pint(parsed_data)
        result_str = transform_ucum_str(parsed_data)
        assert ureg_ucumvert(result_str) == expected_quantity


def test_decibel_milliwatt_is_invalid_ucum_issue62(ucum_parser):
    # UCUM defines B[W] and B[kW] but no milliwatt reference, so "dB[mW]"
    # (pint's dBm) has no UCUM representation and must not parse.
    with pytest.raises(LarkError):
        ucum_parser.parse("dB[mW]")


def test_invalid_ucum_unit_has_clear_message_issue62(ucum_parser):
    with pytest.raises(InvalidUcumError) as excinfo:
        parse_ucum("dB[mW]", ucum_parser)
    msg = str(excinfo.value)
    assert "dB[mW]" in msg  # echoes the offending input
    assert "not a valid UCUM unit" in msg  # domain framing, not parser jargon
    assert "'['" in msg  # names the offending character
    assert "^" in msg  # keeps the caret pointing at the failure
    assert "ANNOTATION" not in msg  # drops grammar terminal names


def test_invalid_ucum_unit_is_larkerror_issue62(ucum_parser):
    # Backward compatibility: callers catching LarkError keep working.
    assert issubclass(InvalidUcumError, LarkError)
    with pytest.raises(LarkError):
        parse_ucum("dB[mW]", ucum_parser)


def test_invalid_ucum_truncated_input_message_issue62(ucum_parser):
    with pytest.raises(InvalidUcumError) as excinfo:
        parse_ucum("m/", ucum_parser)
    assert "end of input" in str(excinfo.value)


def test_from_ucum_raises_clear_message_issue62():
    reg = PintUcumRegistry()
    with pytest.raises(InvalidUcumError):
        reg.from_ucum("dB[mW]")


def test_parse_ucum_builds_parser_when_none_given_issue62():
    # parse_ucum() builds its own parser when none is passed.
    tree = parse_ucum("kg")
    # The root rule of the UCUM grammar is "main_term", so a tree rooted there
    # demonstrates that the self-built parser produced a valid UCUM parse tree.
    assert tree.data == "main_term"


def test_iu_and_lowercase_iu_are_interchangeable(pint_ucum_registry):
    # Arbitrary units, so test_atom_value_matches_definition_in_ucum_essence skips them.
    iu = pint_ucum_registry.from_ucum("[iU]").units
    assert pint_ucum_registry.from_ucum("[IU]").to(iu).magnitude == 1


# UCUM values with fewer digits than pint's, for which ucumvert keeps pint's value.
# Each entry gives the allowed relative deviation; the comment gives UCUM's value
# and pint's value with its source.
UCUM_LESS_PRECISE_VALUES = {
    # UCUM 365.24219 d; pint 365.242190402 d (mean tropical year at J2000)
    "a_t": 2e-9,
    # UCUM 29.53059 d; pint 29.530589 d
    "mo_s": 5e-8,
    # UCUM 3.085678e16 m; pint 3.0856775815e16 m (au / tan(1 arcsec))
    "pc": 2e-7,
    # UCUM 1.054350 kJ; pint 1.0543502645 kJ (cal_th * lb/kg * degR/K)
    "[Btu_th]": 3e-7,
    # UCUM 3.33564e-30 C.m; pint 3.3356409520e-30 C.m (1e-18 statC.cm)
    "D": 3e-7,
    # UCUM 133.3220 kPa; pint 133.322387415 kPa (13595.1 kg/m3 * g_n), not a rounding
    "m[Hg]": 3e-6,
}

# Skipped: special units have no linear definition, arbitrary units are not
# commensurable, and pint makes the mole a base unit instead of 6.02214076e23.
linear_atoms = [
    u
    for u in get_units_with_full_definition()
    if not (u.is_special or u.is_arbitrary) and u.code_cs != "mol"
]


@pytest.mark.parametrize("unit", linear_atoms, ids=[u.code_cs for u in linear_atoms])
def test_atom_value_matches_definition_in_ucum_essence(pint_ucum_registry, unit):
    defining = pint_ucum_registry.from_ucum(unit.defining_unit)
    expected = float(unit.conversion_factor) * defining.magnitude
    value = pint_ucum_registry.from_ucum(unit.code_cs).to(defining.units).magnitude
    rel = UCUM_LESS_PRECISE_VALUES.get(unit.code_cs, 1e-12)
    assert value == pytest.approx(expected, rel=rel, abs=0)


arbitrary_atoms = [
    u.code_cs for u in get_units_with_full_definition() if u.is_arbitrary
]


@pytest.mark.parametrize(
    ("ucum_code", "ref_code"),
    [
        *((atom, "1") for atom in arbitrary_atoms),
        ("[IU]/mL", "/mL"),
        ("[CFU]", "[IU]"),
        ("[arb'U]", "[USP'U]"),
    ],
)
def test_arbitrary_unit_is_not_commensurable_issue90(ucum_code, ref_code):
    # UCUM 24.3: arbitrary units are not commensurable with any other unit
    ureg = PintUcumRegistry()
    ref_units = ureg.from_ucum(ref_code).units
    with pytest.raises(DimensionalityError):
        ureg.from_ucum(ucum_code).to(ref_units)


def test_from_ucum_uses_the_registry_issue79():
    ureg = PintUcumRegistry(non_int_type=Decimal)
    # Quantities of different registries can't be added
    total = ureg.from_ucum("mL") + ureg.Quantity(Decimal(1), "mL")
    assert total.to_base_units().magnitude == Decimal("0.000002")


@pytest.mark.parametrize(
    ("ucum_code", "magnitude"),
    [
        ("mL", Decimal("0.000001")),
        ("/h", 1 / Decimal(3600)),
        ("{rbc}/L", Decimal(1000)),
    ],
)
def test_from_ucum_decimal_registry_issue79(ucum_code, magnitude):
    ureg = PintUcumRegistry(non_int_type=Decimal)
    assert ureg.from_ucum(ucum_code).to_base_units().magnitude == magnitude


@pytest.mark.parametrize(
    "ucum_code",
    [
        c
        for c in dict.fromkeys(
            [*ucum_examples_valid.values(), *get_base_units(), *get_unit_atoms()]
        )
        # from_ucum does not support [pH]; it turns %[slope] into a product.
        if c not in ("[pH]", "%[slope]")
    ],
)
def test_to_ucum_round_trip_issue10(pint_ucum_registry, ucum_code):
    units = pint_ucum_registry.from_ucum(ucum_code).units
    expected = pint_ucum_registry.Quantity(1, units)
    assert pint_ucum_registry.from_ucum(units.to_ucum()) == expected


@pytest.mark.parametrize(
    ("pint_unit", "ucum_code"),
    [
        ("kg/m**3", "kg.m-3"),
        ("m*kg", "kg.m"),
        ("kg*m", "kg.m"),
        ("1/s", "s-1"),
        ("m**2.0", "m2"),
        ("", "1"),
        ("millimeter_Hg", "mm[Hg]"),
        ("decibelwatt", "dB[W]"),
        ("hectobar", "hbar"),
        ("degC", "Cel"),
        # preferred code where several codes denote the same pint unit
        ("liter", "L"),
        ("siemens", "S"),
        ("year", "a"),
        ("month", "mo"),
        ("calorie", "cal"),
        ("IU", "[IU]"),
        ("_10", "10*"),
        ("hp_X", "[hp_X]"),
        ("bit", "bit"),
        ("cord", "[crd_us]"),
        ("square_survey_mile", "[smi_us]"),
        ("thermochemical_british_thermal_unit", "[Btu]"),
        # exact equivalents
        ("watt_hour", "W.h"),
        ("kilowatt_hour", "kW.h"),
        ("watt_hour**2", "W2.h2"),
        ("1/kilowatt_hour", "kW-1.h-1"),
        ("millimolar", "mmol.L-1"),
        ("kilodalton", "ku"),
        ("hectare", "har"),
        ("degC/minute", "K.min-1"),
        ("dtex", "dtex"),
    ],
)
def test_to_ucum_issue10(pint_ucum_registry, pint_unit, ucum_code):
    quantity = pint_ucum_registry.Quantity(5, pint_unit)
    assert quantity.to_ucum() == ucum_code
    assert quantity.units.to_ucum() == ucum_code
    assert quantity.plus_minus(0.1).to_ucum() == ucum_code


@pytest.mark.parametrize(
    ("pint_unit", "named_unit"),
    [
        ("kg/slug", "slug"),
        ("count", "count"),
        ("gauss", "gauss"),
        ("m**0.5", "meter"),
        ("kilofoot", "kilofoot"),
        ("percent*slope", "slope"),
        ("megahectare", "megahectare"),
        ("decibelmilliwatt", "decibelmilliwatt"),
        # Special units are valid only on their own. As strings, pint would read
        # the temperatures as differences.
        (UnitsContainer({"degree_Celsius": 2}), "degree_Celsius"),
        (UnitsContainer({"joule": 1, "degree_Celsius": -1}), "degree_Celsius"),
        ("dB/m", "(delta_)?decibel"),  # pint 0.25 reads a delta unit
    ],
)
def test_to_ucum_without_exact_code_raises_issue10(
    pint_ucum_registry, pint_unit, named_unit
):
    with pytest.raises(NoUcumCodeError, match=rf"'{named_unit}'"):
        pint_ucum_registry.Unit(pint_unit).to_ucum()


@pytest.mark.parametrize(
    ("definition", "pint_unit"),
    [
        ("mug = 350 * milliliter", "mug"),  # not m + ug
        ("kilobyte = 1024 * byte", "kilobyte"),
        ("kilo- = 1024", "kilobyte"),
        ("byte = 7 * bit", "kilobyte"),
        ("month = 30 * day", "month"),
        ("day = 20 * hour", "week"),
        ("watt_hour = 5 * joule", "kilowatt_hour"),
    ],
)
def test_to_ucum_raises_for_custom_definition_issue10(definition, pint_unit):
    ureg = PintUcumRegistry()
    ureg.define(definition)
    with pytest.raises(NoUcumCodeError, match=f"'{pint_unit}'"):
        ureg.Unit(pint_unit).to_ucum()


def test_to_ucum_on_customized_registry_issue10():
    ureg = PintUcumRegistry(non_int_type=Decimal)
    ureg.define("@alias gram = gramme")
    ureg.preprocessors.append(ucum_preprocessor)
    density = ureg("kg") / ureg("m") ** Decimal(3)
    assert density.to(ureg("g/cm3").units).to_ucum() == "g.cm-3"


@pytest.mark.parametrize("pint_unit", EXACT_UCUM_EQUIVALENTS)
def test_exact_equivalent_has_the_same_value_issue10(pint_ucum_registry, pint_unit):
    quantity = pint_ucum_registry.Quantity(1, pint_unit)
    equivalent = pint_ucum_registry.from_ucum(quantity.to_ucum())
    ratio = (equivalent.to_base_units() / quantity.to_base_units()).to("")
    assert ratio.magnitude == pytest.approx(1, rel=1e-12)
