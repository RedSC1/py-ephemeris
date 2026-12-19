"""Astrology API regressions ported from legacy Python and C++ oracle tests."""

import math
import os
from core_test_data import de441_fixture_path

import pytest
import taiyin


@pytest.fixture()
def ctx():
    source_root = os.environ.get("TAIYIN_SOURCE_DIR")
    if source_root:
        source_path = de441_fixture_path(source_root)
        eph = taiyin.Ephemeris(source_paths=[str(source_path)], load_packaged_data=False)
    else:
        # Installed-wheel tests must exercise the package's own data.
        eph = taiyin.Ephemeris()
    with eph.create_context() as context:
        context.configuration.set_geocentric_observer(
            observer_id=taiyin.Body.earth.id, center_id=taiyin.Body.earth.id)
        context.configuration.set_observer_location(taiyin.ObserverLocation(116.3833, 39.9167, 50.0))
        context.configuration.set_route_rule(taiyin.RouteRule.opm2)
        yield context


def test_reference_epoch_registration_and_stale_handle():
    eph = taiyin.Ephemeris()
    tt = taiyin.JulianDate.from_double(2460311.25)
    anchor = eph.register_reference_epoch_ayanamsha_model(10042, tt, 0.3)
    zero = eph.register_reference_epoch_ayanamsha_model(10043, tt, 0.0)
    with eph.create_context() as context:
        api = context.astrology
        value, flags = api.ayanamsha_at_tt(tt, ayanamsha=anchor.model)
        base, _ = api.ayanamsha_at_tt(tt, ayanamsha=zero.model)
        assert math.remainder(value - base, math.tau) == pytest.approx(0.3, abs=1e-12)
        assert flags == taiyin.ResultFlag.none
        with pytest.raises(ValueError, match="already registered"):
            eph.register_custom_ayanamsha_model(10042, lambda _: 0.8)

        eph.clear_custom_ayanamsha_models()
        assert anchor.is_closed and zero.is_closed
        replacement = eph.register_reference_epoch_ayanamsha_model(10042, tt, 0.5)
        try:
            anchor.close()
            current, _ = api.ayanamsha_at_tt(tt, ayanamsha=replacement.model)
            assert math.remainder(current - base, math.tau) == pytest.approx(0.5, abs=1e-12)
        finally:
            replacement.close()
        assert not api.has_ayanamsha_model(replacement.model)


def test_ayanamsha_and_sidereal_position_and_coordinates(ctx):
    tt = taiyin.JulianDate.from_double(2460311.0)
    assert ctx.astrology.has_ayanamsha_model(taiyin.Ayanamsha.lahiri)
    lahiri, lahiri_flags = ctx.astrology.ayanamsha_at_tt(
        tt, ayanamsha=taiyin.Ayanamsha.lahiri
    )
    fagan, fagan_flags = ctx.astrology.ayanamsha_at_tt(tt)
    assert lahiri_flags == fagan_flags == taiyin.ResultFlag.none
    assert 0.0 < lahiri < math.tau
    assert lahiri != fagan

    position, position_flags = ctx.astrology.sidereal_position_at_tt(
        taiyin.Body.sun, tt, ayanamsha=taiyin.Ayanamsha.lahiri,
        flags=(taiyin.PositionFlag.speed,))
    assert position_flags == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    assert position.coordinateFrame is taiyin.SiderealCoordinateFrame.meanEclipticOfDate
    assert abs((position.tropicalLongitudeRadians - position.siderealLongitudeRadians) - lahiri) < 1e-9
    assert math.isfinite(position.siderealLongitudeRateRadiansPerDay)

    coordinates, coordinate_flags = ctx.astrology.sidereal_coordinates_at_tt(
        taiyin.Body.sun, tt, ayanamsha=taiyin.Ayanamsha.lahiri,
        flags=(taiyin.PositionFlag.speed, taiyin.PositionFlag.xyz))
    assert coordinate_flags == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    assert coordinates.isCartesian
    assert len(coordinates.coordinates) == len(coordinates.rates) == 3

    epoch = taiyin.SiderealReferenceEpoch.tt(taiyin.JulianDate.from_double(2451545.0))
    fixed, fixed_flags = ctx.astrology.sidereal_position_at_tt(
        taiyin.Body.sun, tt, reference_plane=taiyin.SiderealReferencePlane.meanEclipticAtEpoch,
        reference_epoch=epoch)
    assert fixed_flags == taiyin.ResultFlag.none
    assert fixed.coordinateFrame is taiyin.SiderealCoordinateFrame.fixedMeanEclipticAtEpoch
    with pytest.raises(ValueError):
        ctx.astrology.sidereal_position_at_tt(
            taiyin.Body.sun, tt, reference_plane=taiyin.SiderealReferencePlane.meanEclipticAtEpoch)


def test_lunar_nodes_and_all_apogee_conventions(ctx):
    tt = taiyin.JulianDate.from_double(2460420.5913274437)
    ut1 = taiyin.JulianDate.from_double(2460420.5905)
    true_node, true_node_flags = ctx.astrology.lunar_true_node_at_tt(tt)
    mean_node, mean_node_flags = ctx.astrology.lunar_mean_node_at_ut1(
        ut1, kind=taiyin.LunarNodeKind.descending
    )
    assert (true_node_flags | mean_node_flags) == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    assert true_node.kind is taiyin.LunarNodeKind.ascending
    assert mean_node.kind is taiyin.LunarNodeKind.descending
    assert math.isfinite(true_node.longitudeRateRadiansPerDay)

    mean, mean_flags = ctx.astrology.lunar_mean_apogee_at_tt(tt)
    osculating, osculating_flags = ctx.astrology.lunar_osculating_apogee_at_tt(tt)
    fitted, fitted_flags = ctx.astrology.lunar_fitted_apogee_at_tt(tt)
    assert (mean_flags | osculating_flags | fitted_flags) == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    assert mean.definition is taiyin.LunarApsisDefinition.delaunayMean
    assert mean.distanceAu is None
    assert osculating.definition is taiyin.LunarApsisDefinition.osculatingTwoBody
    assert osculating.distanceAu > 0.0
    assert fitted.definition is taiyin.LunarApsisDefinition.de441FittedNatural
    assert fitted.distanceAu > 0.0
    assert not fitted.extrapolated

    _, mean_ut1_flags = ctx.astrology.lunar_mean_apogee_at_ut1(ut1)
    assert mean_ut1_flags == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    _, osculating_ut1_flags = ctx.astrology.lunar_osculating_apogee_at_ut1(ut1)
    assert osculating_ut1_flags == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    _, fitted_ut1_flags = ctx.astrology.lunar_fitted_apogee_at_ut1(ut1)
    assert fitted_ut1_flags == taiyin.ResultFlag.none
    assert ctx.last_status == 0
    with pytest.raises(ValueError):
        ctx.astrology.lunar_mean_node_at_tt(tt, flags=(taiyin.PositionFlag.speed,))


def test_houses_match_cpp_swiss_oracle_and_house_placement(ctx):
    jd = taiyin.JulianDate.from_double(2460311.0)
    porphyry, porphyry_flags = ctx.astrology.houses_at_ut1(
        jd, system=taiyin.HouseSystem.porphyry
    )
    placidus, placidus_flags = ctx.astrology.houses_at_ut1(
        jd, system=taiyin.HouseSystem.placidus
    )
    assert porphyry_flags | placidus_flags == taiyin.ResultFlag.none
    degrees = 180.0 / math.pi
    # test_houses_astrology.cpp: kSwissCases[0], 0.01 arcsec tolerance there.
    assert abs(porphyry.ascendantRadians * degrees - 137.955986373727) < 3e-6
    assert abs(porphyry.midheavenRadians * degrees - 39.424973002554) < 3e-6
    assert abs(porphyry.cuspLongitudesRadians[1] * degrees - 165.112315250003) < 3e-6
    # test_houses_astrology.cpp: kSwissPlacidusCases[0].
    assert abs(placidus.cuspLongitudesRadians[1] * degrees - 159.905715838579) < 3e-6
    assert all(math.isfinite(rate) for rate in porphyry.cuspLongitudeRatesRadiansPerDay)
    houses_at_tt, houses_at_tt_flags = ctx.astrology.houses_at_tt(
        jd, system=taiyin.HouseSystem.porphyry
    )
    assert houses_at_tt_flags == taiyin.ResultFlag.none
    assert houses_at_tt.requestedSystem is taiyin.HouseSystem.porphyry
    placement, placement_flags = ctx.astrology.house_position_of(
        porphyry, porphyry.cuspLongitudesRadians[0]
    )
    assert placement_flags == taiyin.ResultFlag.none
    assert placement.houseNumber == 1
    assert placement.fraction == 0.0

    direct, direct_flags = ctx.astrology.houses_from_armc(
        armc_radians=123.456 / degrees, observer_latitude_radians=39.9167 / degrees,
        true_obliquity_radians=23.436 / degrees, system=taiyin.HouseSystem.placidus)
    # test_houses_astrology.cpp: kSwissPlacidusGeometryCases[0].
    assert abs(direct.cuspLongitudesRadians[0] * degrees - 206.656040425304212) < 3e-6
    assert math.isnan(direct.armcRateRadiansPerDay)
    assert ctx.astrology.has_house_system_model(taiyin.HouseSystem.porphyry)


def test_astrology_validates_context_and_input_contract(ctx):
    tt = taiyin.JulianDate.from_double(2460311.0)
    with pytest.raises(ValueError):
        ctx.astrology.sidereal_position_at_tt(taiyin.Body.sun, tt, flags=(taiyin.PositionFlag.xyz,))
    with pytest.raises(ValueError):
        ctx.astrology.houses_from_armc(
            armc_radians=0.0, observer_latitude_radians=math.pi / 2,
            true_obliquity_radians=0.4)
    ctx.close()
    with pytest.raises(RuntimeError):
        ctx.astrology.ayanamsha_at_tt(tt)


@pytest.fixture()
def house_ctx():
    eph = taiyin.Ephemeris(load_packaged_data=False, load_builtin_eop=False)
    with eph.create_context() as context:
        context.configuration.set_observer_location(
            taiyin.ObserverLocation(116.4074, 39.9042, 0.0))
        yield context


@pytest.mark.parametrize("system, cusp_one_deg", [
    (taiyin.HouseSystem.equalMc, 211.227197185054),
    (taiyin.HouseSystem.vehlow, 191.656040425304),
    (taiyin.HouseSystem.sripati, 192.417899885262),
    (taiyin.HouseSystem.meridian, 215.761215908387),
])
def test_added_house_systems_match_swiss(house_ctx, system, cusp_one_deg):
    assert house_ctx.astrology.has_house_system_model(system)
    houses, flags = house_ctx.astrology.houses_from_armc(
        armc_radians=math.radians(123.456), observer_latitude_radians=math.radians(39.9167),
        true_obliquity_radians=math.radians(23.436), system=system)
    assert houses.requestedSystem is houses.resolvedSystem is system
    assert not houses.flags and flags == taiyin.ResultFlag.none
    assert math.degrees(houses.cuspLongitudesRadians[0]) == pytest.approx(cusp_one_deg, abs=1e-8)


def test_traditional_sidereal_houses_keep_whole_sign_boundary(house_ctx):
    astrology = house_ctx.astrology
    ut1 = taiyin.JulianDate.from_double(2460311.0)
    delta_t, _ = house_ctx.time.estimated_delta_t_from_ut1(ut1)
    tt, _ = house_ctx.time.ut1_to_tt(ut1, delta_t)
    options = {"system": taiyin.HouseSystem.wholeSign, "ayanamsha": taiyin.Ayanamsha.lahiri}
    tropical, _ = astrology.houses_at_ut1(ut1, system=taiyin.HouseSystem.wholeSign)
    whole_ut1, ut1_flags = astrology.sidereal_houses_at_ut1(ut1, **options)
    whole_tt, tt_flags = astrology.sidereal_houses_at_tt(tt, **options)
    assert ut1_flags | tt_flags == taiyin.ResultFlag.none
    assert whole_ut1.armcRadians == tropical.armcRadians
    assert math.degrees(tropical.cuspLongitudesRadians[0]) == pytest.approx(120.0)
    assert math.degrees(whole_ut1.ascendantRadians) == pytest.approx(113.779327850706, abs=0.03 / 3600)
    assert math.degrees(whole_ut1.cuspLongitudesRadians[0]) == pytest.approx(90.0)
    assert whole_ut1.cuspLongitudeRatesRadiansPerDay == (0.0,) * 12
    assert whole_tt.cuspLongitudesRadians == pytest.approx(whole_ut1.cuspLongitudesRadians)
    assert whole_tt.ascendantRadians == pytest.approx(whole_ut1.ascendantRadians, abs=1e-6)

    fixed, _ = astrology.sidereal_houses_at_tt(
        tt, system=taiyin.HouseSystem.meridian, ayanamsha=taiyin.Ayanamsha.lahiri,
        reference_plane=taiyin.SiderealReferencePlane.meanEclipticJ2000)
    assert len(fixed.cuspLongitudesRadians) == 12
    with pytest.raises(ValueError):
        astrology.sidereal_houses_at_tt(
            tt, reference_plane=taiyin.SiderealReferencePlane.meanEclipticAtEpoch)


def test_geometric_placement_keeps_legacy_longitude_helper(house_ctx):
    astrology = house_ctx.astrology
    placidus = taiyin.HouseSystem.placidus
    geometry = {
        "armc_radians": math.radians(50), "observer_latitude_radians": math.radians(35),
        "true_obliquity_radians": math.radians(23.4), "system": placidus,
    }
    houses, _ = astrology.houses_from_armc(**geometry)
    lon = math.radians(147.019089355885)
    longitude_only, _ = astrology.house_position_of(houses, lon)
    geometric, flags = astrology.house_position_from_ecliptic(
        **geometry, ecliptic_longitude_radians=lon, ecliptic_latitude_radians=math.radians(5))
    assert (longitude_only.houseNumber, geometric.houseNumber) == (1, 12)
    assert geometric.fraction > 0.95
    assert flags == taiyin.ResultFlag.none

    morinus = {
        **geometry, "armc_radians": 0.0, "true_obliquity_radians": math.radians(23.44),
        "system": taiyin.HouseSystem.morinus, "ecliptic_longitude_radians": math.radians(15),
    }
    first, _ = astrology.house_position_from_ecliptic(**morinus, ecliptic_latitude_radians=0.0)
    second, _ = astrology.house_position_from_ecliptic(
        **morinus, ecliptic_latitude_radians=math.radians(85))
    assert first == second
    assert first.continuousHousePosition == pytest.approx(10.542681456778519, abs=1e-10)


def test_geometric_placement_ut1_and_tt_agree(house_ctx):
    astrology = house_ctx.astrology
    ut1 = taiyin.JulianDate.from_double(2460311.0)
    delta_t, _ = house_ctx.time.estimated_delta_t_from_ut1(ut1)
    tt, _ = house_ctx.time.ut1_to_tt(ut1, delta_t)
    arguments = (math.radians(97), math.radians(5))
    options = {"system": taiyin.HouseSystem.meridian}
    from_ut1, ut1_flags = astrology.geometric_house_position_at_ut1(ut1, *arguments, **options)
    from_tt, tt_flags = astrology.geometric_house_position_at_tt(tt, *arguments, **options)
    assert ut1_flags | tt_flags == taiyin.ResultFlag.none
    assert from_ut1.houseNumber == from_tt.houseNumber
    assert from_ut1.continuousHousePosition == pytest.approx(
        from_tt.continuousHousePosition, abs=1e-6)
    with pytest.raises(taiyin.UnsupportedOperationError):
        astrology.geometric_house_position_at_ut1(ut1, *arguments, system=taiyin.HouseSystem.equal)


def test_koch_warning_is_opt_in_and_per_call(house_ctx):
    astrology = house_ctx.astrology
    geometry = {
        "armc_radians": math.pi / 2, "observer_latitude_radians": math.radians(76),
        "true_obliquity_radians": math.radians(23.44),
        "system": taiyin.HouseSystem.koch, "ecliptic_longitude_radians": math.radians(185),
        "ecliptic_latitude_radians": 0.0,
    }
    with pytest.raises(taiyin.EphemerisRouteError) as caught:
        astrology.house_position_from_ecliptic(**geometry)
    assert caught.value.status_code == taiyin.StatusCode.ephemerisEvaluationFailed
    approximate, flags = astrology.house_position_from_ecliptic(**geometry, allow_koch_approx=True)
    assert approximate.continuousHousePosition == pytest.approx(1.209784319237579, abs=2e-8)
    assert flags == house_ctx.last_result_flags == taiyin.ResultFlag.kochApprox

    regular_geometry = {
        **geometry, "armc_radians": math.radians(50), "observer_latitude_radians": math.radians(35),
        "ecliptic_longitude_radians": math.radians(97), "ecliptic_latitude_radians": math.radians(5),
    }
    strict, strict_flags = astrology.house_position_from_ecliptic(**regular_geometry)
    also_strict, allowed_flags = astrology.house_position_from_ecliptic(
        **regular_geometry, allow_koch_approx=True)
    assert strict == also_strict
    assert strict_flags == allowed_flags == house_ctx.last_result_flags == taiyin.ResultFlag.none


@pytest.mark.parametrize("model, swiss_degrees", [
    (taiyin.Ayanamsha.trueRevati, 20.04129478048281),
    (taiyin.Ayanamsha.truePushya, 22.72322168145249),
    (taiyin.Ayanamsha.trueMula, 24.57610301527330),
])
def test_added_ayanamsha_presets_match_swiss_at_j2000(ctx, model, swiss_degrees):
    assert ctx.astrology.has_ayanamsha_model(model)
    offset, flags = ctx.astrology.ayanamsha_at_tt(
        taiyin.JulianDate.from_double(2451545.0), ayanamsha=model)
    assert flags == taiyin.ResultFlag.none
    assert math.degrees(offset) == pytest.approx(swiss_degrees, abs=0.1 / 3600)


def test_custom_astrology_callbacks_keep_legacy_registration_shape():
    eph = taiyin.Ephemeris(load_packaged_data=False, load_builtin_eop=False)
    context = eph.create_context()
    ayanamsha = eph.register_custom_ayanamsha_model(
        100100, lambda request: request.julian_date_tt.day_fraction,
        reference_precession_model=taiyin.PrecessionModel.iau2006)
    houses = eph.register_custom_house_system_model(
        100100, lambda request: [request.ascendant_radians + index for index in range(12)])
    try:
        assert context.astrology.has_ayanamsha_model(ayanamsha.model)
        # The default public ayanamsha path includes longitude nutation, so
        # it is close to (rather than bit-identical with) the callback value.
        value, result_flags = context.astrology.ayanamsha_at_tt(
            taiyin.JulianDate(2451545, 0.25), ayanamsha=ayanamsha.model
        )
        assert result_flags == taiyin.ResultFlag.none
        assert abs(value - 0.25) < 1e-3
        direct, direct_flags = context.astrology.houses_from_armc(
            armc_radians=1.0, observer_latitude_radians=0.5,
            true_obliquity_radians=0.4, system=houses.model)
        assert direct_flags == taiyin.ResultFlag.none
        assert direct.requestedSystem == houses.model
        assert direct.cuspLongitudesRadians[0] == pytest.approx(
            (direct.ascendantRadians + 0.0) % math.tau)
    finally:
        houses.close()
        ayanamsha.close()
    assert houses.is_closed and ayanamsha.is_closed
