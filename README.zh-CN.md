# py-ephemeris（“Taiyin”）

[English README](README.md) · [功能指南](docs_cn/index.md) · [API Reference（English）](docs/api.md) ·
[精度与性能](docs_cn/accuracy-and-performance.md)

用一套 Python API 算行星位置、查日月食、做农历和公历互转。安装
`py-ephemeris`，然后 `import taiyin`。包内带
[Taiyin Ephemeris](https://github.com/RedSC1/taiyin-ephemeris) C++ 内核、
DE442 主星数据、部分小行星数据和精简星表，起步不用另找 DLL 或下载星历。

```bash
python -m pip install py-ephemeris
```

- **做观测工具：** 查恒星位置、算站心坐标、日出日落、晨昏、月相和日月食。
- **做历法和排盘：** 查农历、节气、干支和占星宫位；八字、紫微斗数分别按需安装
  [`py-ephemeris-bazi`](packages/taiyin-bazi/) 和
  [`py-ephemeris-ziwei`](packages/taiyin-ziwei/)。
- **需要控制口径时：** 可传分段儒略日、显式选择改正模型、读取每次调用的结果标志，
  也可以加入自己的 JPL BSP/SPK 数据和自定义模型。

**精度有实测。** 本开发分支更新了 DE442 数据。对照原始 JPL 星历密集采样，
[C++ 发布验证](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.3.0/doc_cn/ephemeris_data_packages.md#随附-de442-精度验证)
的几何方向最大差为地心 **0.368 mas**、日心 **0.258 mas**。这是压缩还原误差，
不是绝对天体测量精度。已发布 Python 包的实测见[精度与性能](docs_cn/accuracy-and-performance.md)。

**发布状态：** PyPI 的 1.1.0 已支持原生八字反查；本分支的 1.3.0 内核、新数据和新增
占星接口还未发到 PyPI。见[变更记录](CHANGELOG.md)和[兼容性说明](docs_cn/index.md#兼容性说明)。

## 快速开始

### 星体位置

```python
import taiyin

eph = taiyin.Ephemeris()
ctx = eph.create_context()
instant_ut1 = taiyin.JulianDate.from_double(2460409.25)

mars, mars_flags = ctx.position.at_ut1(
    taiyin.Body.mars,
    instant_ut1,
    flags=(taiyin.PositionFlag.radians,),
)
state, state_flags = ctx.position.state_at_ut1(taiyin.Body.mars, instant_ut1)

print("火星黄经、黄纬和距离：", mars)
print("火星笛卡尔位置（AU）：", state.position_au)
```

`Ephemeris()` 会自动加载 wheel 随附的 DE442 衍生数据。位置服务同时支持
TT、TDB、UTC、批量计算、速度和加速度。

### Windows 编译器策略

发布的 `win_amd64` wheel 使用 MinGW-w64 GCC 构建；它是 Taiyin C++ 核心在
Windows x64 上推荐的发布工具链。`win_arm64` wheel 使用原生 ARM64 的
llvm-mingw Clang/LLD 工具链。MSVC 保留在核心仓库 CI 中做兼容性验证，属于尽力
支持，不作为 Windows wheel 发布的阻塞条件。

新建 context 默认开启光行时、年周光行差和仅太阳的引力偏折；
`PositionFlag.speed` 可与这些改正同时使用。单次计算可用
`PositionFlag.no_aberr` 或 `PositionFlag.no_gdefl` 分别关闭，也可以传入多个
自定义偏折体。详见[位置、观测者与视位置改正](docs_cn/positions-and-observers.md#视位置改正)。

### 日食与月食

```python
search_start = taiyin.AstroDateTime(2024, 1, 1).to_julian_date()

solar_eclipse, solar_flags = ctx.eclipses.next_solar_at_ut1(search_start)
lunar_eclipse, lunar_flags = ctx.eclipses.next_lunar_at_ut1(search_start)

print("下一次日食：", solar_eclipse.kinds, solar_eclipse.maximum)
print("下一次月食：", lunar_eclipse.kinds, lunar_eclipse.maximum)
```

日月食服务还支持各接触时刻、地方见食、全球日食路线与地图产品，
以及指定观测者的可见性计算。

### 中国历法与干支

```python
from datetime import datetime, timedelta, timezone

local_time = taiyin.AstroDateTime(2003, 3, 13, 14, 15)  # UTC+08:00
instant_utc = taiyin.JulianDate.from_datetime(
    datetime(
        2003, 3, 13, 14, 15,
        tzinfo=timezone(timedelta(hours=8)),
    )
)

# 公历日期 → 农历日期。
lunar, lunar_flags = ctx.chinese_calendar.from_solar(taiyin.SolarDate(2003, 3, 13))
print("农历：", lunar)

# 同一民用时间和天文瞬间 → 年、月、日、时四柱。
pillars, pillar_flags = ctx.chinese_calendar.four_pillars(instant_utc, local_time)
print("四柱：", pillars)
print("日柱纳音：", ctx.ganzhi.nayin_element(pillars.day))
```

农历、节气、干支和四柱均属于主包 `taiyin`。详见
[农历与干支历指南](docs_cn/chinese-calendar-and-ganzhi.md)。带时区的 Python
`datetime` 只负责确定物理瞬间；绑定的中国历法 context 仍负责当地时区与日界规则。

`context.time.scales_from_utc()` 会应用 context 配置的 EOP、闰秒、Delta-T 与
TDB 策略；TAI、TT、UT1、TDB 可以分别通过 `tai_to_utc()`、`tt_to_utc()`、
`ut1_to_utc()`、`tdb_to_utc()` 转回 UTC，也提供对应的自动 UT1 路线。

## Astrology（宫位与恒星黄道）

宫位、ayanamsha、岁差和章动均属于主包 `taiyin`，无需安装八字扩展：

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
print("恒星黄道太阳：", degrees(sun.siderealLongitudeRadians))
print("上升点：", degrees(houses.ascendantRadians))
print("十二宫头：", [degrees(value) for value in houses.cuspLongitudesRadians])
```

## 八字扩展

八字以单独的 native wheel 发布：

```bash
python -m pip install py-ephemeris-bazi
```

```python
import taiyin_bazi

# bazi() 会按需加载已安装的 taiyin_bazi 扩展。
ctx = eph.create_context()
bazi = ctx.bazi()
result, result_flags = bazi.calculate_local(
    local_time,
    gender=taiyin_bazi.BaziGender.male,
)
year_ten_god = bazi.get_ten_god(
    result.pillars.day.stem_id,
    result.pillars.year.stem_id,
)

print("四柱：", result.pillars)
print("起运时间：", result.qiyun.startCivilTime)
print("起运年龄：", result.qiyun.startAgeYears)
print("年干十神：", year_ten_god)
print("透干十神：", result.chart.visibleTenGods)
```

性别仅用于起运方向约定；四柱和 `BaziChart` 本身不区分性别。详见
[八字指南](docs_cn/bazi.md)。

八字也可以把地方视太阳时（命理软件常称“真太阳时”）作为虚拟出生钟表时间。应从
唯一的 UTC 物理瞬间和出生地经度推导真太阳时，再传给四柱与起运接口；不要把校正后的
钟表时间直接交给 `calculate_local()`。完整代码见
[八字真太阳时排盘](docs_cn/bazi.md#真太阳时排盘)。

## 紫微斗数扩展

紫微斗数是独立 native 包，但从同一个 `EphemerisContext` 创建，会继承其中国历法策略与
星历数据：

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

life = chart.palace(taiyin_ziwei.ZiweiPalace.life)
print(chart.anchors.ziwei, [star.key for star in life.stars])
```

包括本命盘、独立 TOML 规则选项（含水土/火土十二长生）、庙旺与四化叠加、大限至流时、早晚子时导航，以及
Tier-1 出生时段反查。详见[紫微斗数指南](docs_cn/ziwei.md)和
[可运行示例](docs/examples/ziwei_extension.md)。

真太阳时紫微盘应先从 UTC 瞬间和经度推导真太阳钟表，再调用
`ziwei.create_chart(instant_utc, true_solar_time, ...)`。这样真实瞬间仍是唯一事实来源，
不会把校正后的钟表误当成第二个民用时间。完整代码见
[紫微真太阳时排盘](docs_cn/ziwei.md#真太阳时排盘)。

## 随附数据

默认 wheel 包含大约 1550–2650 年范围的 DE442 衍生主要天体 OPM2 数据、
部分小行星 OPM2、土星/天王星形心修正、近似开普勒回退轨道，以及 lite 恒星表。
DE441 不在当前 Python wheel 内；可通过 `data_root` 或 `source_paths` 增加
外部 DE441、BSP/SPK、卫星或小天体文件。

完整说明见 [数据包与外部数据指南](docs_cn/data.md)。

## 文档

- [中文功能指南索引](docs_cn/index.md)
- [可运行示例说明（英文）](docs/examples/)
- [完整 API Reference（英文）](docs/api.md)

对于短命令行脚本，Python 的对象回收已足够；长时间运行的应用可以显式调用
`close()`，或使用 context manager。
