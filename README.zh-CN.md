# py-ephemeris（“Taiyin”）

[English README](README.md) · [功能指南](docs_cn/index.md) · [API Reference（English）](docs/api.md) ·
[精度与性能](docs_cn/accuracy-and-performance.md)

用一个 Python 包算行星位置、查日月食，还能查中国农历和干支。安装
`py-ephemeris` 后直接 `import taiyin`：wheel 内带
[Taiyin Ephemeris](https://github.com/RedSC1/taiyin-ephemeris) C++ 内核和
JPL DE442 衍生主星数据，**首次运行不用另外下载星历，也不用找 DLL**。

## 快速开始

```sh
python -m pip install py-ephemeris
```

找出 2024 年的第一次日食，再查食甚对应的中国农历。食甚按 UT1 是 4 月 8 日，
但北京时间已经是 4 月 9 日。

```python
import taiyin
eph = taiyin.Ephemeris()
ctx = eph.create_context()
start = taiyin.JulianDate.from_double(2460310.5)  # 2024 年 1 月 1 日 00:00 UT1
mars, _ = ctx.position.at_ut1(taiyin.Body.mars, start)
eclipse, _ = ctx.eclipses.next_solar_at_ut1(start)
lunar, _ = ctx.chinese_calendar.from_solar(taiyin.SolarDate(2024, 4, 9))
print(f"火星黄经： {mars[0]:.2f}°")
print(f"下一次日食食甚：JD(UT1) {eclipse.maximum.to_double():.3f}")
lunar_date = f"{lunar.year}-{lunar.month:02d}-{lunar.day:02d}"
print(f"农历（北京时间 4 月 9 日）： {lunar_date}")
```

```text
火星黄经： 267.31°
下一次日食食甚：JD(UT1) 2460409.262
农历（北京时间 4 月 9 日）： 2024-03-01
```

### 接下来能做什么

- **做观测工具：** 算[星体与观测者位置](docs_cn/positions-and-observers.md)，
  查恒星、日出日落、晨昏、月相，以及日月食的全球或地方情况。
- **做历法和排盘：** 主包支持农历、节气、干支、宫头和恒星黄道位置。
  [八字](packages/taiyin-bazi/)和[紫微斗数](packages/taiyin-ziwei/)按需另装。
- **自己选数据：** 可以[加载原始 JPL BSP/SPK 或 OPM2 文件](docs_cn/data.md)，
  也可以显式选择时间尺度、改正模型并读取每次调用的结果标志。

### 随包数据与精度

| 主星数据路线 | 大致覆盖 | 怎么用 | 实测方向误差 |
| --- | --- | --- | --- |
| [内置半解析模型](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/doc_cn/semi_analytic_ephemeris.md) | 天文年 −6000 至 +10000 | 没有更高优先级的可用星历时回退，无需下载 | 1600–2200 年对照 DE441：水星至海王星日心 **0.0132–0.0364″ RMS**，月球地心 **0.129″ RMS** |
| [DE442 压缩星历（OPM2）](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/doc_cn/ephemeris_data_packages.md#随附-de442-精度验证) | 约 1550–2650 年 | 1.6.0 wheel 随包自带 | 相对原始 DE442，采样最大误差：地心 **0.000368″**、日心 **0.000201″** |
| [全量 DE441 压缩星历（OPM2）](https://github.com/RedSC1/taiyin-ephemeris/releases/tag/opm2-de441-full-v2) | 约公元前 13,200 年至公元 17,191 年 | 单独下载 | [地心采样最大误差](https://github.com/RedSC1/taiyin-ephemeris/blob/v1.6.0/doc_cn/ephemeris_data_packages.md#相对-de441-的全量精度验证) **0.000379″**，相对原始 DE441 |
| 原始 JPL BSP/SPK | 以具体文件为准 | 自行加载 | 直接求值，不经过 OPM2 压缩 |

这里比较的是几何方向误差。半解析列的是现代区间的均方根误差（RMS），
压缩星历列的是各自覆盖区间内的采样最大值，并非同一批历元的对拍，也不是
视位置或日食时刻的误差上限。各天体和远古区间见[精度与性能说明](docs_cn/accuracy-and-performance.md)。

### 主包自带的宫制和恒星表

- **宫头：** 1.1.0 支持整宫、等宫、Porphyry、Placidus、Koch、Regiomontanus、
  Campanus、Alcabitius、Polich/Page 和 Morinus。1.3.0 再加 Equal MC、Vehlow、
  Sripati 和 Meridian，合计 **14 种**。
- **恒星黄道与落宫：** 1.3.0 支持恒星黄道宫头，还有 **8 种宫制可以按各自的几何定义落宫**，
  不只是看星体黄经落在两个宫头之间。Morinus 走赤道网格，不用目标的黄纬。
  内置 **9 套 ayanamsha**，含 Lahiri、Fagan/Bradley、True Chitra、True Revati、
  True Pushya、True Mula。详见[宫制和恒星黄道指南](docs_cn/astrology-and-houses.md)。
- **[Lite 恒星表](docs_cn/fixed-stars.md)：** 自动加载，约 **0.56 MB**，含 **2,057 条记录、
  12,242 个别名**。收录 Stellarium 中国星官连线和西方黄道十二星座连线用到的全部 HIP 恒星，
  可以直接查「角宿一」「织女一」等传统星名。

wheel 还带部分小行星 OPM2 数据以及土星、天王星形心修正。

1.6.0 使用 Taiyin C++ 1.6.0 内核，并随包提供新版 DE442 数据。
见[变更记录](CHANGELOG.md)和[兼容性说明](docs_cn/index.md#兼容性说明)。

## 更多例子

下面的片段沿用快速开始的 `eph` 和 `ctx`。长期运行的应用建议用 context
manager 或显式关闭 context。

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
原生集成测试使用 C++ 源码树中的 `tests/data/de441-600y` 测试数据，
同时兼容旧版 1.3.0 内核的目录布局；该测试数据不随 wheel 分发。

完整说明见 [数据包与外部数据指南](docs_cn/data.md)。

### Windows 编译器策略

发布的 `win_amd64` wheel 使用 MinGW-w64 GCC 构建；它是 Taiyin C++ 核心在
Windows x64 上推荐的发布工具链。`win_arm64` wheel 使用原生 ARM64 的
llvm-mingw Clang/LLD 工具链。MSVC 保留在核心仓库 CI 中做兼容性验证，属于尽力
支持，不作为 Windows wheel 发布的阻塞条件。

## 文档

- [中文功能指南索引](docs_cn/index.md)
- [可运行示例说明（英文）](docs/examples/)
- [完整 API Reference（英文）](docs/api.md)

对于短命令行脚本，Python 的对象回收已足够；长时间运行的应用可以显式调用
`close()`，或使用 context manager。

## 农历日界

固定时区下，`utcBoundaryEndJd` 是 UTC 儒略日。从达到或超过该值的第一个当地午夜起，农历按 UT1 加原时区偏移归日。省略时使用内核默认切换点，不随自定义 ΔT 改变；传 `math.inf` 可持续使用 UTC。1972 年以前和平太阳时经度日界仍使用 UT1。通用时间转换不受影响。Python 工厂方法使用参数名 `utc_boundary_end_jd`。

```python
config = taiyin.ChineseCalendarConfig.local_astronomical_utc_offset(
    480, utc_boundary_end_jd=2792453.0
)
```

## 闰秒与汉堡虚星

用 `UtcDateTime(57753, 86400500000000)` 表示 2016-12-31 23:59:60.5 UTC（MJD、日内纳秒）。
转 TT：`UtcDateTime.from_calendar(AstroDateTime(2016, 12, 31, 23, 59, 60.5)).to_tt()`；反向：`UtcDateTime.from_tt(tt)`。TAI 同理。物理转换按 1972 年起的闰秒表校验，不用 UT1 估算闰秒。

单独下载[汉堡八虚星合包](https://github.com/RedSC1/taiyin-ephemeris/tree/v1.6.0/extras/hamburg-neely)，在创建上下文前调用 `runtime.add_source_path("hamburg-neely.tkc1")`。
用 `HamburgPlanet.cupido` 等编号。日心几何位置只需该表；地心视位置需另加载覆盖太阳与地球的 JPL DE BSP，保持 AUTO 路由。


## 许可证

本项目自有的 Python 绑定代码和文档采用 [Apache-2.0](LICENSE)。
随包的 C++ 内核、第三方素材和数据保留各自的原始条款及署名，见 [NOTICE](NOTICE)。
