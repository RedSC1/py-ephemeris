# Changelog

## 1.6.0

- Use Taiyin C++ 1.6.0 (C ABI 11), including local-midnight TT comparisons and an optional `utcBoundaryEndJd` for fixed-offset lunar calendars.
- Adopt the updated future ΔT forecast and preserve fractional-day precision in distant new moon searches.
- Add leap-second-preserving UtcDateTime conversions and HamburgPlanet IDs for explicit TKC1 loading.

## 1.4.1

- Build all three packages against Taiyin C++ 1.4.1 (C ABI 11), inheriting
  corrected solar eclipse map geometry, future ΔT prediction and UTC civil
  calendar day boundaries. Bundled DE442 data is unchanged.

## 1.4.0

- Build all three packages against the published Taiyin C++ 1.4.0 core (C ABI 11).
- Expose selectable lunar tidal acceleration and Delta-T presets, additional astrology
  options and explicit precise local eclipse visibility.
- Ship the refreshed DE442 bundle and retain DE441 test fixtures outside wheels.
- Inherit the native eclipse, Earth orientation, ephemeris evaluation and boundary fixes.

## 1.3.0

- Add Equal MC, Vehlow, Sripati, and Meridian houses, plus traditional sidereal
  house cusps and geometric house placement at UT1, TT, or explicit ARMC.
- Keep longitude-only placement unchanged. An explicitly enabled Koch
  approximation reports `ResultFlag.kochApprox` on the call that used it.
- Add opt-in True Revati, True Pushya, and True Mula ayanamsha presets without
  changing the default, and register custom mean offsets at a reference TT
  epoch without a Python callback.
- Pin all three Python packages to C++ `v1.3.0` and refresh the bundled DE442
  OPM2 data.
- License the original bindings and documentation in all three Python packages
  under Apache-2.0. Preserve the separate native and third-party license terms
  and attribution.

## 1.1.0

- Add `BaziContext.reverse_lookup_at_ut1` and `BaziReverseCandidate`, reusing
  the native C++ search and returning `(candidates, result_flags)`.
- Support all three chart clocks and rat-hour rules, precise/historical Jie
  boundaries, half-open clipping/merging, and independent-context concurrency.
- Reuse the base astronomy runtime through a checked, append-only private
  capsule; BaZi does not load a second runtime or depend on Ziwei.
- Build all three packages against Taiyin C++ `v1.1.0`, retaining C ABI 11.
  Include the historical-pillar and apparent-solar inverse boundary fixes.
- Document UT1/UTC distinctions, explicit EOP policy and reverse lookup in
  English and Chinese; verify the new API in clean-source and wheel tests.

## 1.0.0

- First stable release of the core, BaZi, and Ziwei packages, built against
  Taiyin C++ `v1.0.0` (C ABI 11).
- Preserve the APIs and numerical algorithms validated in 1.0.0rc3.
- Document the 1.x compatibility policy for result tuples, typed exceptions,
  context ownership, and matching native builds.
- Refresh release and source-build documentation in English and Chinese.

## 1.0.0rc3

- Rebuild all three packages against Taiyin C++ `v1.0.0-rc.3` (C ABI 11).
- Use model-consistent long-term precession, obliquity, sidereal-time, and
  topocentric observer transforms throughout the native core.
- No Python API changes.

## 1.0.0rc2

- Rebuild all three packages against Taiyin C++ `v1.0.0-rc.2` (C ABI 11).
- Include precision-correct SPK record selection near fractional segment
  boundaries and refreshed 1962–2025 Delta-T control points from IERS C04.
- No Python API changes.

## 1.0.0rc1

- Add Gregorian-day and lunar-day chart factories for the BaZi and Ziwei
  extensions.
- Add explicit fixed-offset, mean-solar, and apparent-solar chart clocks to
  the high-level BaZi and Ziwei factories.
- Distinguish physical `instantUtc`, original civil `clockTime`, and effective
  BaZi `chartTime`; retain `localTime` as a compatibility alias.
- Pin all three packages to the Taiyin C++ `v1.0.0-rc.1` source release.

## 1.0.0b12

- Add BaZi Shen Sha catalogs, immutable user modules, rule selections, and
  standalone evaluation contexts with explicit close/context-manager support.
- Pin all three packages to public Taiyin `v1.0.0-beta.12` and the same verified
  source archive checksum. No local developer checkout is needed by users.
- Validate the shared release pin and build/install all three isolated sdists
  in CI, including custom Shen Sha callback tests.

## 1.0.0b11

- Pin all three source builds to Taiyin `v1.0.0-beta.11` (C ABI 11)
  with its verified archive hash. This includes stricter Ziwei JSON validation
  and the historical later-nine effective-year correction.
- Add `ZiweiClock` and explicit UT1 clock conversion, natal/flow, navigation,
  and reverse-search methods. Solar clocks invert each target independently;
  physical Jie boundaries remain separate from virtual day/hour labels.
- Align Python calendar facts with historical year labels and logical Rat-hour
  dates; preserve historical month sequences and phase-preserving navigation.
- Remove Python's duplicate calendar, flow, reverse-search and hour-stepping
  logic. Bind the original C++ Ziwei adapters; their astronomy calls use a
  version-checked private function table into the base extension. There is
  still only one ephemeris runtime.
- Rebuild the base, BaZi and Ziwei packages together against the new core.

## 1.0.0b10

- Pin all three builds to Taiyin `v1.0.0-beta.10` with a verified archive hash.
- Reduce solar-eclipse cone-search overhead without changing the public API
  or the physical model; retain the original near-tangent evaluation path.

## 1.0.0b9

- Add immutable Ziwei natal edits, life-palace shifts and reset.
- Add separate manual, index-v1, number-v1 and OS-random casting charts,
  with star/brightness/transformation queries and missing-input records.
- Pin all three builds to Taiyin `v1.0.0-beta.9` with a verified archive hash.
- Preserve Python None/bool semantics in placement override snapshots.

## 1.0.0b8

- Update the native source baseline to Taiyin 1.0.0-beta.7.
- Add removable Ziwei JSON option modules for stars, brightness, Si-Hua, flow
  stars, and master tables without replacing bundled TOML options.
- Expose whether each Ziwei registry entry is a natal or flow-only star.

## 1.0.0b7

- Bundle the regenerated lite TSC1 catalog with 2,057 stars and 12,242
  aliases, including every HIP star used by Stellarium's Chinese and
  western-zodiac line figures.
- Update the native source baseline to Taiyin 1.0.0-beta.6.

## 1.0.0b6

- Update the pinned native core to Taiyin 1.0.0-beta.5.
- Allow solar apparent calculations with Shapiro delay enabled to skip the
  Sun's excluded self-deflector instead of failing on singular geometry.
- Avoid unsupported internal-visibility attributes in MinGW builds.

## 1.0.0b5

- Separate the caller's fixed civil-clock UTC offset from a mean-solar
  meridian used to assign new moons and solar terms to calendar days.
- Let BaZi and Ziwei local/instant conveniences retain the configured legal
  clock while a local astronomical calendar is rebuilt at another meridian.

## 1.0.0b4

- Update the pinned native core to Taiyin 1.0.0-beta.4 and C ABI 10.
- Add the three explicit Chinese-calendar policies: historical China,
  standard China, and locally reconstructed astronomical calendars.
- Preserve historical month identity and corrected month-building metadata in
  Ziwei flow resolution, including reform-year and leap-month boundaries.
- Expose Ziwei flow-month physical sequence, effective month, written month
  name, and palace-month strategy separately so leap-month schools can choose
  their palace rule without changing calendar facts.
- Canonicalize only the final civil/mean-solar/apparent-solar chart clock at
  exact floating-point hour boundaries; physical UTC and general astronomy
  time conversions remain unchanged.
- Keep Ziwei natal and flow calculations aligned with the selected virtual
  clock and Rat-hour policy.

## 1.0.0b3

- Update the native baseline to Taiyin 1.0.0-beta.3.
- Ship the base, BaZi, and Ziwei distributions as separate wheels from one
  repository.
