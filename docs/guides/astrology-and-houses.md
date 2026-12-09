# Sidereal astrology and houses

Sidereal positions, ayanamsha, lunar points, and house systems belong to the
base `taiyin` package. They do not require `py-ephemeris-bazi`.

```python
import math
import taiyin

eph = taiyin.Ephemeris()
ctx = eph.create_context()
ut1 = taiyin.JulianDate.from_double(2460310.5)
ctx.configuration.set_observer_location(
    taiyin.ObserverLocation(118.582, 37.449, 20.0)
)

sun, sun_flags = ctx.astrology.sidereal_position_at_ut1(
    taiyin.Body.sun,
    ut1,
    ayanamsha=taiyin.Ayanamsha.lahiri,
    flags=(taiyin.PositionFlag.speed,),
)
houses, house_flags = ctx.astrology.houses_at_ut1(
    ut1,
    system=taiyin.HouseSystem.porphyry,
)

degrees = lambda radians: math.degrees(radians) % 360.0
print(degrees(sun.siderealLongitudeRadians))
print(sun.siderealLongitudeRateRadiansPerDay)
print(degrees(houses.ascendantRadians))
print(sun_flags | house_flags)
```

`sidereal_position_at_ut1()` is not a separate ephemeris route. It starts from
the context's tropical position pipeline and then applies the selected
ayanamsha/reference-plane policy. It therefore inherits the default
light-time, annual-aberration, and Sun-deflection configuration. Passing
`PositionFlag.speed` also returns the sidereal longitude rate used for
retrograde detection; speed and the default solar deflector are compatible.
The same per-call `no_aberr`, `no_gdefl`, `astrometric`, and `truepos` flags
described in the [position guide](positions-and-observers.md#apparent-corrections)
remain available when a different convention is intentional.

Built-in ayanamshas include Fagan/Bradley, Lahiri, Raman, Krishnamurti,
Galactic Center 0 Sagittarius, True Chitra, True Revati, True Pushya, and
True Mula. The default is still Fagan/Bradley. The 14 house systems include
Equal MC (`equalMc`), Vehlow, Sripati, and Meridian.

## Sidereal cusps and geometric placement

`houses_at_ut1()` and `houses_at_tt()` are tropical. For traditional
sidereal houses, pass the same ayanamsha you use for planetary positions:

```python
sidereal_houses, flags = ctx.astrology.sidereal_houses_at_ut1(
    ut1,
    system=taiyin.HouseSystem.wholeSign,
    ayanamsha=taiyin.Ayanamsha.lahiri,
)
```

The cusps and Ascendant are sidereal, but ARMC remains equatorial. Use
`sidereal_houses_at_tt()` for a TT input. Fixed-epoch and invariable-plane
projections are not supported for houses.

`house_position_of(houses, longitude_radians)` locates a longitude between
cusps in the same zodiac. For a geometric placement, pass the object's
**true tropical ecliptic longitude and latitude of date**, in radians:

```python
placement, flags = ctx.astrology.geometric_house_position_at_ut1(
    ut1, math.radians(97), math.radians(5), system=taiyin.HouseSystem.placidus,
)
print(placement.houseNumber, placement.continuousHousePosition)
```

Use `geometric_house_position_at_tt()` for TT, or
`house_position_from_ecliptic()` with explicit ARMC, observer latitude,
and true obliquity. The geometric methods support Placidus, Koch,
Regiomontanus, Campanus, Alcabitius, Polich/Page, Meridian, and Morinus
(which uses longitude only). Koch is strict by default;
`allow_koch_approx=True` allows a limiting-arc solution where defined.
`ResultFlag.kochApprox` is set only if that approximation was actually used.

The API returns radians and numerical house cusps. Sign formatting, aspect
interpretation, chart glyphs, and UI are intentionally left to the Python
caller. For a fixed mean offset at a TT reference epoch, use
`eph.register_reference_epoch_ayanamsha_model(10042, reference_tt, math.radians(23.75))`.
Use the returned handle's `model` in astrology calls and close the handle
when finished. The offset is tropical minus sidereal longitude. This form
does not call Python while calculating. For other conventions, register an
ayanamsha or house callback; see the [API reference](../api.md).
