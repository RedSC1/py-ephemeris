import math

import pytest
import taiyin


def test_core_160_future_delta_t():
    eph = taiyin.Ephemeris(load_packaged_data=False)
    context = eph.create_context()
    for year, expected in ((2000, 63.8285276), (2027, 69.3090088), (2100, 95.94877435888071)):
        scales, _ = context.time.estimated_scales_from_ut1(
            taiyin.AstroDateTime(year, 1, 1)
        )
        assert math.isclose(scales.delta_t_seconds, expected, rel_tol=0, abs_tol=1e-9)


def test_tidal_acceleration_custom_preset_and_context_isolation():
    eph = taiyin.Ephemeris(load_packaged_data=False)
    first = eph.create_context()
    second = eph.create_context()
    instant = taiyin.AstroDateTime(1000, 1, 1)
    for ctx in (first, second):
        ctx.time.set_allow_utc_out_of_range_estimate(True)
        ctx.time.set_delta_t_model(taiyin.DeltaTModel.estimatedDe441,
                                   taiyin.EphemerisFamily.de441)
    baseline, _ = second.time.scales_from_utc(instant)
    first.time.set_lunar_tidal_acceleration(taiyin.LunarTidalAccelerationMode.explicit,
                                            arcsec_per_century2=-23.0)
    explicit, _ = first.time.scales_from_utc(instant)
    assert abs(explicit.delta_t_seconds - baseline.delta_t_seconds) > 1
    first.time.register_lunar_tidal_acceleration(18403, -23.0)
    first.time.set_lunar_tidal_acceleration_model(18403)
    registered, _ = first.time.scales_from_utc(instant)
    assert registered.delta_t_seconds == explicit.delta_t_seconds
    unchanged, _ = second.time.scales_from_utc(instant)
    assert unchanged.delta_t_seconds == baseline.delta_t_seconds
    with pytest.raises(ValueError):
        first.time.set_lunar_tidal_acceleration(taiyin.LunarTidalAccelerationMode.explicit)
    first.time.set_lunar_tidal_acceleration_model(taiyin.LunarTidalAccelerationModel.de441)
    restored, _ = first.time.scales_from_utc(instant)
    assert math.isclose(restored.delta_t_seconds, baseline.delta_t_seconds, abs_tol=1e-9)
