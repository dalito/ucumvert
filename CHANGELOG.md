# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

## [0.6.0] - 2026-12-22

- Add the method `to_ucum()` to quantities, measurements and units of `PintUcumRegistry` by @dalito in
  [#106](https://github.com/dalito/ucumvert/pull/106).
  It returns the UCUM code of the unit and raises `NoUcumCodeError` if UCUM cannot express the
  unit exactly.
- Fix `hbar` (hectobar), which was converted to the reduced Planck constant, by @dalito in
  [#106](https://github.com/dalito/ucumvert/pull/106).

## [0.5.0] - 2026-12-22

- Update to UCUM 2.3: support the new units `[UA]`, `D` (debye), `[Torr]`, `[acr_ft]`,
  `[acr_i]` and the Shore hardness scales `[Shore_A_scale]`, `[Shore_D_scale]` and
  `[Shore_OO_scale]` by @dalito in [#94](https://github.com/dalito/ucumvert/pull/94).
- Fix the value of the phot (`ph`) to 10⁴ lx by @dalito in [#94](https://github.com/dalito/ucumvert/pull/94).
  UCUM 2.2 had 10⁻⁴ lx, so conversions involving `ph` change by a factor of 10⁸.
- Fix the US survey lengths `[rd_us]`, `[ch_us]`, `[lk_us]`, `[fth_us]`, `[fur_us]`,
  `[srd_us]` and `[acr_us]` with pint 0.26, which bases its rod, chain, acre etc. on the
  international foot, by @dalito in [#94](https://github.com/dalito/ucumvert/pull/94).
  pint now names them `rod_us`, `chain_us`, `link_us`, `fathom_us`, `furlong_us`,
  `square_rod_us` and `acre_us`.
- Update the grammar before running the other CLI commands by @dalito in
  [#97](https://github.com/dalito/ucumvert/pull/97).
- Fix units that deviated from `ucum-essence.xml` by @dalito in [#99](https://github.com/dalito/ucumvert/pull/99):
  `'` and `''` are minute and second of arc, `[cft_i]` and `[cyd_i]` cubic foot and
  yard, `g%` is g/dL, and `[rd_br]`, `[in_br]`, `[Btu]`, `cal_[15]`, `[didot]` and
  `[cicero]` have the UCUM values.
  Several of these units have new pint names, e.g. `gram_percent`.
- **Breaking:** `G`, `Mx` and `Oe` use UCUM's SI definitions by @dalito in
  [#99](https://github.com/dalito/ucumvert/pull/99). They map to `gauss_ucum`,
  `maxwell_ucum` and `oersted_ucum` and convert to SI units such as tesla. Converting
  them to pint's Gaussian `gauss`, `maxwell` or `oersted` now raises `DimensionalityError`.
- **Breaking:** A leading solidus inverts only the unit that follows it, so `/s.m` is m/s, by @dalito
  in [#100](https://github.com/dalito/ucumvert/pull/100). Before, it inverted the whole
  term. `parse_ucum` returns a different tree for such codes.
- Define the printer's point `[pnt_pr]` and pica `[pca_pr]` as in UCUM, 0.013837 in, instead of
  the TeX point by @dalito in [#104](https://github.com/dalito/ucumvert/pull/104). pint names
  them `american_printers_point` and `american_printers_pica`.

## [0.4.0] - 2026-12-09

- Handle EOF and Ctrl-C gracefully in interactive mode by @Qrytics in #88
- Fix values of `[Cal]`, `[LPF]`, `[in_i'Hg]` and `[in_i'H2O]` to match UCUM 2.2 by @dalito in [#91](https://github.com/dalito/ucumvert/pull/91)
- **Breaking:** UCUM arbitrary units (`[IU]`, `[CFU]`, `[arb'U]`, ...) are no longer
  commensurable with other units (UCUM 24.3) by @dalito in [#91](https://github.com/dalito/ucumvert/pull/91).
  Converting them to `dimensionless`, to plain counts or to another arbitrary unit
  now raises `DimensionalityError`. `[IU]` and `[iU]` stay interchangeable, and
  prefixed forms such as `m[IU]` still convert.

## [0.3.3] - 2026-11-06

- Support pint 0.26 by @dalito in [#84](https://github.com/dalito/ucumvert/pull/84)
- Parse from_ucum into the registry instance by @adrianschneider94 in [#80](https://github.com/dalito/ucumvert/pull/80)
- Convert a lone UCUM annotation to unity by @dalito in [#86](https://github.com/dalito/ucumvert/pull/86)
- Harden GitHub workflows by @dalito in [#87](https://github.com/dalito/ucumvert/pull/87)

## [0.3.2] - 2026-06-04

- Fix decibel (dB) parsing of logarithmic units (#62) by @dalito in [#75](https://github.com/dalito/ucumvert/pull/75)
- Clearer error message for invalid UCUM units by @dalito in [#76](https://github.com/dalito/ucumvert/pull/76)
- Group dependabot PRs by @dalito in [#72](https://github.com/dalito/ucumvert/pull/72)

## [0.3.1] - 2025-12-04

- Change requires-python to >=3.11 by @dalito in [#63](https://github.com/dalito/ucumvert/pull/63).
  This fixes an oversight in the previous release.

## [0.3.0] - 2025-09-02

This release requires Python 3.11+ and pint >= 0.25.0.

- Adapt to changed default units of pint 0.25 by @dalito in [#54](https://github.com/dalito/ucumvert/pull/54)
- Adjust python versions in CI (add 3.14, drop 3.9 & 3.10) by @dalito in [#55](https://github.com/dalito/ucumvert/pull/55)

## [0.2.2] - 2025-05-10

- Fix UndefinedUnitError('tan') by @marqueurs404 in [#47](https://github.com/dalito/ucumvert/pull/47)
- Update actions and project to Python 3.13 by @dalito in [#48](https://github.com/dalito/ucumvert/pull/48)

## [0.2.1] - 2024-09-10

- Fix wrong parsing of ucum unit with prefixes reported in #24 by @dalito in [#25](https://github.com/dalito/ucumvert/pull/25)

## [0.2.0] - 2024-08-25

- Update to new UCUM version v2.2 (June-2024) by @dalito in [#17](https://github.com/dalito/ucumvert/pull/17)
- Corrected typo in pint unit name of "arbitrary_unit" (as part of [#17](https://github.com/dalito/ucumvert/pull/17))

## [0.1.2] - 2024-02-12

- Explain grammar details by @dalito in [#7](https://github.com/dalito/ucumvert/pull/7)
- Fixed links to GitHub project in `pyproject.toml`

## [0.1.1] - 2024-01-16

- Fix Python 3.8 compatibility

## [0.1.0] - 2024-01-16

Initial release to PyPI.

[Unreleased]: https://github.com/dalito/ucumvert/compare/v0.6.0...HEAD
[0.6.0]: https://github.com/dalito/ucumvert/compare/v0.5.0...v0.6.0
[0.5.0]: https://github.com/dalito/ucumvert/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/dalito/ucumvert/compare/v0.3.3...v0.4.0
[0.3.3]: https://github.com/dalito/ucumvert/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/dalito/ucumvert/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/dalito/ucumvert/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/dalito/ucumvert/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/dalito/ucumvert/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/dalito/ucumvert/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/dalito/ucumvert/compare/v0.1.2...v0.2.0
[0.1.2]: https://github.com/dalito/ucumvert/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/dalito/ucumvert/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/dalito/ucumvert/releases/tag/v0.1.0
