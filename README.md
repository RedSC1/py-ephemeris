# py-ephemeris ("Taiyin")

[中文 README](README.zh-CN.md) · [Guides and API](docs/index.md) · [PyPI](https://pypi.org/project/py-ephemeris/)

Planetary positions, eclipse searches, and the Chinese lunar calendar in one
Python package. Install `py-ephemeris` and `import taiyin`: the wheel comes
with the native [Taiyin Ephemeris](https://github.com/RedSC1/taiyin-ephemeris)
engine and JPL DE442-derived planetary data. **No first-run download or
separate DLL setup.**

## Quick start

```sh
python -m pip install py-ephemeris
```

Find the first solar eclipse of 2024, then look up the Chinese lunar date.
Greatest eclipse occurred on April 8 in UT1, already April 9 in China.

```python
import taiyin
eph = taiyin.Ephemeris()
ctx = eph.create_context()
start = taiyin.JulianDate.from_double(2460310.5)  # 2024-01-01, 00:00 UT1
mars, _ = ctx.position.at_ut1(taiyin.Body.mars, start)
eclipse, _ = ctx.eclipses.next_solar_at_ut1(start)
lunar, _ = ctx.chinese_calendar.from_solar(taiyin.SolarDate(2024, 4, 9))
print(f"Mars longitude: {mars[0]:.2f}°")
print(f"Next solar eclipse: JD(UT1) {eclipse.maximum.to_double():.3f}")
lunar_date = f"{lunar.year}-{lunar.month:02d}-{lunar.day:02d}"
print(f"Chinese lunar date (April 9 in China): {lunar_date}")
```

```text
Mars longitude: 267.31°
Next solar eclipse: JD(UT1) 2460409.262
Chinese lunar date (April 9 in China): 2024-03-01
```

### Where to go next

- **Plan observations:** [positions and observers](docs/guides/positions-and-observers.md),
  fixed stars, rise/set, twilight, and [local or global eclipses](docs/examples/eclipse_and_visibility.md).
- **Build calendars or charts:** Chinese lunar dates, solar terms, Ganzhi,
  house cusps, and sidereal positions in the core package. Add
  [BaZi](packages/taiyin-bazi/) or [Ziwei Doushu](packages/taiyin-ziwei/) only
  if you need them.
- **Choose your own data:** load [original JPL BSP/SPK kernels or OPM2 files](docs/bundled-data.md)
  and use explicit time scales and per-call flags when you need control over
  the calculation.

### Data and accuracy at a glance

| Planetary source | Major-body coverage | How to get it | Measured angular error |
| --- | --- | --- | --- |
| [Built-in semi-analytical model](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/docs/semi_analytic_ephemeris.md) | Approx. astronomical years −6000 to +10000 | Fallback when no higher-priority source covers the request | In 1600–2200 vs DE441: **0.0132–0.0364″ RMS** for Mercury through Neptune (heliocentric), **0.129″ RMS** for the Moon (geocentric) |
| [DE442 OPM2](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/docs/ephemeris_data_packages.md#bundled-de442-validation) | Approx. 1550–2650 | Bundled in 1.6.0 | Sampled maximum vs original DE442: **0.000368″** geocentric, **0.000201″** heliocentric |
| [Full-range DE441 OPM2](https://github.com/RedSC1/taiyin-ephemeris/releases/tag/opm2-de441-full-v2) | Approx. 13,200 BCE to 17,191 CE | Separate download | [Sampled maximum](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/docs/ephemeris_data_packages.md#full-range-validation-against-de441) vs original DE441: **0.000379″** geocentric |
| Original JPL BSP/SPK | Depends on the kernel | Supply a kernel | Evaluated directly; no OPM2 compression step |

These are geometric direction metrics, not accuracy bounds for final
apparent positions or eclipse times. The semi-analytical row reports RMS on a
modern grid; the OPM2 rows report sampled maxima over their product ranges.
They are not a same-grid benchmark. See the [accuracy notes](docs/accuracy-and-performance.md)
for body-specific and long-range results.

### Built-in houses and fixed stars

- **House cusps:** Release 1.1.0 includes Whole Sign, Equal, Porphyry,
  Placidus, Koch, Regiomontanus, Campanus, Alcabitius, Polich/Page, and Morinus.
  Version 1.3.0 adds Equal MC, Vehlow, Sripati, and Meridian (**14 total**).
- **Astrology in 1.3.0:** [sidereal house cusps](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/docs/astrology_houses.md#sidereal-house-cusps)
  and **nine built-in ayanamshas**, including Lahiri, Fagan/Bradley, True Chitra,
  True Revati, True Pushya, and True Mula.
  [Geometric house placement](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/docs/astrology_houses.md#geometric-house-placement)
  is available for **eight** systems, separately from longitude-only placement.
  Morinus uses its equatorial grid without the target’s ecliptic latitude.
- **[Lite fixed-star catalog](docs/guides/fixed-stars.md):** **2,057 entries, 12,242 aliases**, about
  **0.56 MB**. Loaded automatically. It includes every HIP star used
  in Stellarium’s Chinese and twelve Western zodiac line figures, with names
  such as `角宿一` and `织女一`.

The wheel also includes selected asteroid files and Saturn/Uranus
center-of-body corrections.

Version 1.6.0 uses Taiyin C++ 1.6.0 and includes the refreshed DE442 bundle.
See the [changelog](CHANGELOG.md) and [compatibility policy](docs/api.md#compatibility-policy).

## More examples

The snippets below continue from the quick start's `eph` and `ctx`.
For long-lived applications, use a context manager or close the context
explicitly.

New contexts enable light-time, annual aberration, and Sun-only gravitational
deflection by default. `PositionFlag.speed` works with those corrections; use
`PositionFlag.no_aberr` or `PositionFlag.no_gdefl` to disable one for a call.
Custom multi-body deflector lists are also supported. See
[Positions and observers](docs/guides/positions-and-observers.md#apparent-corrections).

### Solar and lunar eclipses

```python
search_start = taiyin.AstroDateTime(2024, 1, 1).to_julian_date()

solar_eclipse, solar_flags = ctx.eclipses.next_solar_at_ut1(search_start)
lunar_eclipse, lunar_flags = ctx.eclipses.next_lunar_at_ut1(search_start)

print("Next solar eclipse:", solar_eclipse.kinds, solar_eclipse.maximum)
print("Next lunar eclipse:", lunar_eclipse.kinds, lunar_eclipse.maximum)
print("Execution flags:", solar_flags | lunar_flags)
```

The eclipse service also supports contact times, local circumstances, global
routes and map products, and observer-specific visibility.

### Chinese calendar and Ganzhi

```python
from datetime import datetime, timedelta, timezone

local_time = taiyin.AstroDateTime(2003, 3, 13, 14, 15)  # UTC+08:00
instant_utc = taiyin.JulianDate.from_datetime(
    datetime(
        2003, 3, 13, 14, 15,
        tzinfo=timezone(timedelta(hours=8)),
    )
)

# Gregorian date → Chinese lunar date.
lunar, lunar_flags = ctx.chinese_calendar.from_solar(
    taiyin.SolarDate(2003, 3, 13)
)
print("Lunar date:", lunar)

# The same civil time and astronomical instant → year/month/day/hour pillars.
pillars, pillar_flags = ctx.chinese_calendar.four_pillars(instant_utc, local_time)
print("Four pillars:", pillars)
print("Execution flags:", lunar_flags | pillar_flags)
print("Day NaYin:", ctx.ganzhi.nayin_element(pillars.day))
```

`taiyin` includes the Chinese calendar and Ganzhi APIs directly; this part
does not need another import or extension module. A timezone-aware Python
`datetime` identifies the physical instant; the bound Chinese-calendar context
still controls its own local timezone and day-boundary policy.

`context.time.scales_from_utc()` applies the context's EOP, leap-second,
Delta-T, and TDB policies. TAI, TT, UT1, and TDB values can be converted back
with `tai_to_utc()`, `tt_to_utc()`, `ut1_to_utc()`, and `tdb_to_utc()`;
automatic UTC/TAI/TT/TDB-to-UT1 routes are available as matching methods.

## Astrology

Sidereal positions, ayanamsha, house systems, precession, and nutation are
built into the base `taiyin` package:

```python
import math

ctx.configuration.set_observer_location(
    taiyin.ObserverLocation(118.582, 37.449, 0.0)
)
degrees = lambda radians: math.degrees(radians) % 360.0

sun, sun_flags = ctx.astrology.sidereal_position_at_ut1(
    taiyin.Body.sun,
    instant_utc,
    ayanamsha=taiyin.Ayanamsha.lahiri,
)
houses, house_flags = ctx.astrology.houses_at_ut1(
    instant_utc, system=taiyin.HouseSystem.porphyry
)
print("Sidereal Sun:", degrees(sun.siderealLongitudeRadians))
print("Ascendant:", degrees(houses.ascendantRadians))
print("House cusps:", [degrees(value) for value in houses.cuspLongitudesRadians])
```

## BaZi extension

Install the separate BaZi distribution before importing `taiyin_bazi`:

```bash
python -m pip install py-ephemeris-bazi
```

```python
import taiyin_bazi

# BaZi is created from the same Ephemeris runtime and inherits its data setup.
ctx = eph.create_context()
bazi = ctx.bazi()
result, result_flags = bazi.calculate_local(
    local_time,
    gender=taiyin_bazi.BaziGender.male,
)
# Or combine a calendar day with explicit clock fields.
result, result_flags = bazi.calculate_solar_day(
    taiyin.SolarDate(2003, 3, 13), hour=14, minute=15,
    gender=taiyin_bazi.BaziGender.male,
)
year_ten_god = bazi.get_ten_god(
    result.pillars.day.stem_id,
    result.pillars.year.stem_id,
)

print("Four pillars:", result.pillars)
print("Qi-Yun start:", result.qiyun.startCivilTime)
print("Qi-Yun start age:", result.qiyun.startAgeYears)
print("Year-stem Ten God:", year_ten_god)
print("Visible Ten Gods:", result.chart.visibleTenGods)
```

Gender is needed for the Qi-Yun direction convention, but not for the four
pillars or the BaZi chart itself. Other house systems and BaZi options are
listed in the [API reference](docs/api.md).

BaZi can also use local apparent solar time (often called "true solar time")
as its chart clock. Pass `clock=BaziClock(BaziClockMode.apparentSolar,
longitudeRadians)` to a high-level factory; it preserves the one physical
instant and reports original `clockTime` and effective `chartTime`. See the
[BaZi true-solar-time example](docs/guides/bazi.md#local-apparent-true-solar-time).

## Ziwei Doushu extension

Ziwei Doushu is a separate optional native package. It shares the calculation
context's Chinese-calendar policy and ephemeris data:

```bash
python -m pip install py-ephemeris-ziwei
```

```python
import taiyin_ziwei

ctx = eph.create_context()
ziwei = ctx.ziwei()
chart, chart_flags = ziwei.calculate_local(
    taiyin.AstroDateTime(2003, 3, 13, 14, 15),
    gender=taiyin_ziwei.ZiweiGender.male,
)
# `calculate_solar_day(...)` and `calculate_lunar_day(...)` are also available.

life = chart.palace(taiyin_ziwei.ZiweiPalace.life)
print(chart.anchors.ziwei, [star.key for star in life.stars])
```

It includes natal charts, independent TOML rule selections, brightness and
transformation overlays, decade through hourly flow layers, logical early/late
Rat-hour navigation, and finite Tier-1 birth-time reverse lookup. See the
[Ziwei guide](docs/guides/ziwei.md) and its runnable
[example](docs/examples/ziwei_extension.md).

Applications can add removable JSON option modules over the selected TOML
profile without rebuilding the native library:

```python
ruleset = taiyin_ziwei.ZiweiRuleset().add_module(
    taiyin_ziwei.ZiweiJsonRuleModule(
        label="app-school",
        starsJson='[{"key":"ziwei","rule":{"type":"constant","value":5}}]',
    )
)
selection = taiyin_ziwei.ZiweiOptionSelection(
    placement={"ziwei": "app-school"},
)
ziwei = ctx.ziwei(selection=selection, ruleset=ruleset)
ruleset = ruleset.remove_module("app-school")
```

Bundled TOML options cannot be overwritten or removed. A module label names
all options and new stars contributed by that module; removing the label clears
the complete contribution. New star entries are marked by `ZiweiStar.isNatal`;
flow-only stars remain distinguishable.

For a true-solar-time chart, pass an explicit `ZiweiClock` to
`calculate_local()`, `calculate_instant()`, or either day factory. The physical
instant remains authoritative instead of treating the corrected clock as a
second civil timestamp. See the
[Ziwei true-solar-time example](docs/guides/ziwei.md#local-apparent-true-solar-time).

## Bundled data

`Ephemeris()` uses the package's own `taiyin/data/index.opc` automatically.
The default data bundle includes a DE442-derived major-body OPM2 product over
approximately 1550–2650, selected precise asteroid OPM2 files, compact
Saturn/Uranus center-of-body corrections, and approximate Kepler fallback
elements. DE441 data are not bundled in the Python wheel; provide them through
an explicit `data_root` or `source_paths` when needed. The optional
[full-range DE441 OPM2 package](https://github.com/RedSC1/taiyin-ephemeris/releases/tag/opm2-de441-full-v2)
is available as a separate download covering approximately 30,000 years.
Users may also add NASA/JPL's original BSP/SPK files directly,
including DE441, planetary-satellite, and small-body kernels.

The bundled lite fixed-star table is loaded automatically by `Ephemeris()`
when packaged data are enabled. It contains 2,057 stars and 12,242 aliases,
including every HIP star used by Stellarium's Chinese and western-zodiac line
figures. It remains available for explicit reload after
`eph.star_catalog.clear()`:

```python
from pathlib import Path
import taiyin

eph = taiyin.Ephemeris()
eph.star_catalog.clear()  # optional: reset the process-wide catalog
lite_stars = Path(taiyin.__file__).resolve().parent / "data" / "stars" / "catalogs" / "lite" / "stars-bright-v5.tsc1"
eph.star_catalog.add_tsc1(str(lite_stars))

ctx = eph.create_context()
antares, star_flags = ctx.stars.at_ut1(
    "antares", taiyin.JulianDate.from_double(2460310.5)
)
assert ctx.last_status == 0
```

See [bundled data](docs/bundled-data.md), the
[default-data example](docs/examples/default_data.md), and the
[eclipse/visibility example](docs/examples/eclipse_and_visibility.md).
Task-oriented documentation is in the [feature guides](docs/guides/index.md).
The public API is documented in
[`docs/api.md`](docs/api.md).

Start with the [getting started guide](docs/getting-started.md) for runnable
planet, star, calendar, and eclipse examples. Optional-extension walkthroughs
are available for [BaZi](docs/examples/bazi_extension.md) and
[Ziwei Doushu](docs/examples/ziwei_extension.md).

## Development

Source builds prefer a Taiyin C++ checkout next to this repository. If that
checkout is absent—as it normally is when building from an sdist—CMake fetches
the public `v1.6.0` source archive and verifies its pinned SHA-256
before compiling it into the extension. Set `TAIYIN_SOURCE_DIR` explicitly to
develop against another local C++ checkout.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[test]" \
  --config-settings=cmake.define.TAIYIN_SOURCE_DIR=../taiyin-ephemeris
TAIYIN_SOURCE_DIR=../taiyin-ephemeris python -m pytest
```

The wheel includes the same default `taiyin/data` directory. `Ephemeris()`
uses its valid `index.opc` automatically and falls back to discovering OPM2,
SPK, TKE1, and TKC1 sources below that directory when the index is missing or
stale:

```python
import taiyin

eph = taiyin.Ephemeris()
context = eph.create_context()
```

Pass `data_root="/path/to/other/data"` to select a separate or extended data
set instead.

Optional or user-provided solar-system shards can additionally be supplied as
files or directories through `source_paths=[...]`. The source-tree test suite
may deliberately select a DE441 fixture to keep fixed numeric oracles
independent of the default package's route priority. In Taiyin Ephemeris
1.6.0 source checkouts, this fixture lives at `tests/data/de441-600y`;
the tests also recognize the older layout when using older 1.3.0 checkouts.
These test data are not part of the Python wheel.

### Windows compiler policy

Published `win_amd64` wheels are built with MinGW-w64 GCC, the recommended
Windows x64 release toolchain for the Taiyin C++ core. `win_arm64` wheels use
the native ARM64 llvm-mingw Clang/LLD toolchain. MSVC is kept in the core CI as
a compatibility target and is supported on a best-effort basis; it does not
decide whether a Windows wheel is released.

## Chinese lunar month strings

Traditional month names are normalized in Python and then validated by the
configured native calendar during conversion:

```python
import taiyin

context = taiyin.Ephemeris().create_context()
lunar = taiyin.LunarDate.from_string(2003, "九月", 1)
solar, solar_flags = context.chinese_calendar.from_lunar(lunar)

leap_month = taiyin.LunarDate.from_string(2023, "闰二月", 15)
historical = taiyin.LunarDate.from_string(-209, "后九月", 15)
```

The parser accepts `正`/`正月`, `一` through `十二`, `冬`, `腊`, `闰五`,
`后九`, `拾贰`, and `十三`; a trailing `月` is optional. The Python parser
only creates a structured `LunarDate`. Month existence and the actual 29/30-day
limit remain native Chinese-calendar responsibilities. Invalid names, absent
leap months, and days outside the selected month's length raise `ValueError`;
ephemeris coverage and runtime failures remain runtime errors.

## Chinese calendar day boundary

For a fixed offset, `utcBoundaryEndJd` is a UTC Julian date. The first local
midnight at or after it starts UT1-based days, with the same offset. Omit it
for the core default or use `math.inf` to keep UTC. Custom ΔT does not move the
cutoff. Pre-1972 dates and mean-solar meridians still use UT1. This does not
change general time conversions. The Python factory keyword is `utc_boundary_end_jd`.

```python
config = taiyin.ChineseCalendarConfig.local_astronomical_utc_offset(
    480, utc_boundary_end_jd=2792453.0
)
```

## Leap seconds and Hamburg hypothetical planets

`UtcDateTime(57753, 86400500000000)` denotes 2016-12-31 23:59:60.5 UTC
(MJD and nanoseconds of day). Convert to TT with `UtcDateTime.from_calendar(AstroDateTime(2016, 12, 31, 23, 59, 60.5)).to_tt()` and back with
`UtcDateTime.from_tt(tt)`. TAI has matching methods. Physical conversions validate against
the leap table starting in 1972; they do not estimate leap labels via UT1.

Download the optional [eight-orbit catalog](https://github.com/RedSC1/taiyin-ephemeris/tree/v1.6.0/extras/hamburg-neely) and call
`runtime.add_source_path("hamburg-neely.tkc1")` before creating a context.
Use `HamburgPlanet.cupido` and the other preset IDs. Only the catalog is
needed for heliocentric geometric positions. For geocentric apparent
positions also load a JPL DE BSP covering Sun and Earth and retain AUTO routing.


## License

The original Python bindings and documentation are licensed under
[Apache-2.0](LICENSE). Bundled native components, third-party material, and data
retain their own license terms and attribution; see [NOTICE](NOTICE).
