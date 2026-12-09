# 恒星黄道、岁差与分宫制

恒星黄道位置、ayanamsha、月亮交点/近地点、岁差章动模型和分宫制均属于主包
`taiyin`，不需要安装 `py-ephemeris-bazi`。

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
print("执行标记：", sun_flags | house_flags)
```

`sidereal_position_at_ut1()` 不是另一条独立星历路线。它先使用 context 的回归黄道
位置管线，再应用指定的 ayanamsha 与参考平面策略，因此会继承默认的光行时、年周
光行差和太阳引力偏折设置。传入 `PositionFlag.speed` 后还会返回用于判断逆行的恒星
黄道经度速度；`speed` 与默认太阳偏折体可以同时使用。若确实要切换计算口径，也可
使用[位置指南](positions-and-observers.md#视位置改正)所述的 `no_aberr`、`no_gdefl`、
`astrometric` 和 `truepos`。

内置 ayanamsha 包括 Fagan/Bradley、Lahiri、Raman、Krishnamurti、
Galactic Center 0 Sagittarius、True Chitra、True Revati、True Pushya 和
True Mula，默认仍为 Fagan/Bradley。现有 14 种宫制，包括新增的 Equal MC
（`equalMc`）、Vehlow、Sripati 和 Meridian。

## 恒星黄道宫头与几何落宫

`houses_at_ut1()` 和 `houses_at_tt()` 仍返回回归黄道宫头。要算传统恒星黄道
宫头，选择和星体位置相同的 ayanamsha：

```python
sidereal_houses, flags = ctx.astrology.sidereal_houses_at_ut1(
    ut1,
    system=taiyin.HouseSystem.wholeSign,
    ayanamsha=taiyin.Ayanamsha.lahiri,
)
```

宫头和上升点是恒星黄道经度，ARMC 仍是赤道角。TT 输入用
`sidereal_houses_at_tt()`，宫头暂不支持固定历元黄道或不变面投影。

`house_position_of(houses, longitude_radians)` 把经度落到同一黄道的宫头之间。
要按照宫制的几何定义落宫，传入同一时刻的**当天真回归黄经和黄纬**，单位为弧度：

```python
placement, flags = ctx.astrology.geometric_house_position_at_ut1(
    ut1, math.radians(97), math.radians(5), system=taiyin.HouseSystem.placidus,
)
print(placement.houseNumber, placement.continuousHousePosition)
```

TT 输入用 `geometric_house_position_at_tt()`；已知 ARMC、观测纬度和真黄赤
交角时可直接调用 `house_position_from_ecliptic()`。几何落宫支持 Placidus、
Koch、Regiomontanus、Campanus、Alcabitius、Polich/Page、Meridian 和
Morinus（只用黄经）。Koch 默认严格求解；显式传 `allow_koch_approx=True`
才允许在可用时采用极限弧近似。只有实际用了近似，本次返回的 flags 才会包含
`ResultFlag.kochApprox`。

API 返回数值弧度和宫头。星座文字、相位解释、盘面符号和 UI 应由 Python 调用层实现。
如果只需在指定 TT 历元定义一个平均偏移，可以调用
`eph.register_reference_epoch_ayanamsha_model(10042, reference_tt, math.radians(23.75))`。
偏移量是回归黄经减恒星黄经，单位弧度。计算时传注册句柄的 `model`，用完关闭句柄。
这种注册不需要 Python 回调；其他自定义 ayanamsha 和分宫制仍可使用回调。
细节见[英文 API Reference](../docs/api.md)。
