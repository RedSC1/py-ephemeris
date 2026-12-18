# Taiyin 1.4.0 integration

This development branch targets the C++ 1.4.0 core across the three Python packages. Isolated builds use the same verified, immutable public source commit `85bd24c3b15c29be917f56950ee965195c27089a`, without requiring a release tag. Local development can use a matching checkout via `TAIYIN_SOURCE_DIR`.

```python
from taiyin import (
    DeltaTModel, EphemerisFamily, LunarTidalAccelerationModel,
    SiderealReferencePlane, HouseSystem,
)

context.time.set_delta_t_model(DeltaTModel.estimatedDe441, EphemerisFamily.de441)
context.time.set_lunar_tidal_acceleration_model(LunarTidalAccelerationModel.de441)
houses, flags = context.astrology.sidereal_houses_at_tt(
    tt, system=HouseSystem.meridian,
    reference_plane=SiderealReferencePlane.meanEclipticJ2000,
)
```

Tidal acceleration is selected independently of the ephemeris route. For a custom
numeric preset, use `context.time.register_lunar_tidal_acceleration(id, value)`
(arcseconds per century squared, ID >= 1000), then select it on the context.
Use `LocalSolarEclipseVisibilityOption.preciseVisibility` or
`LocalLunarEclipseVisibilityOption.preciseVisibility` when full horizon
search is required; the native default is the fast path.
