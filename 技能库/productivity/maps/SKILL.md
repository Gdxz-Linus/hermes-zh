---
name: maps
description: "用于通过 OpenStreetMap/OSRM 进行地理编码、兴趣点检索、路线规划与时区查询时。"
version: 1.2.0
author: Mibayy
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [maps, geocoding, places, routing, distance, directions, nearby, location, openstreetmap, nominatim, overpass, osrm]
    category: productivity
    requires_toolsets: [terminal]
    supersedes: [find-nearby]
---

# Maps 技能

基于免费开放数据源的位置智能。8 条命令，44 个 POI
类别，零依赖（仅使用 Python 标准库），无需 API 密钥。

数据源：OpenStreetMap/Nominatim、Overpass API、OSRM、TimeAPI.io。

本技能取代旧的 `find-nearby` 技能 —— find-nearby 的全部
功能均由下文的 `nearby` 命令覆盖，并提供相同的
`--near "<place>"` 快捷方式与多类别支持。

## 何时使用

- 用户发送 Telegram 位置图钉（消息中含纬度/经度）→ `nearby`
- 用户需要某个地名的坐标 → `search`
- 用户已有坐标并需要地址 → `reverse`
- 用户询问附近的餐厅、医院、药店、酒店等 → `nearby`
- 用户需要驾车/步行/骑行距离或行程时间 → `distance`
- 用户需要两地之间的逐步导航 → `directions`
- 用户需要某位置的时区信息 → `timezone`
- 用户需要在地理区域内检索 POI → `area` + `bbox`

## 前提条件

Python 3.8+（仅使用标准库 —— 无需 pip 安装）。

脚本路径：`~/.hermes/skills/maps/scripts/maps_client.py`

## 命令

```bash
MAPS=~/.hermes/skills/maps/scripts/maps_client.py
```

### search — 对地名进行地理编码

```bash
python $MAPS search "Eiffel Tower"
python $MAPS search "1600 Pennsylvania Ave, Washington DC"
```

返回：lat、lon、显示名称、类型、边界框、重要性评分。

### reverse — 由坐标得到地址

```bash
python $MAPS reverse 48.8584 2.2945
```

返回：完整地址分解（街道、城市、州/省、国家、邮编）。

### nearby — 按类别查找地点

```bash
# By coordinates (from a Telegram location pin, for example)
python $MAPS nearby 48.8584 2.2945 restaurant --limit 10
python $MAPS nearby 40.7128 -74.0060 hospital --radius 2000

# By address / city / zip / landmark — --near auto-geocodes
python $MAPS nearby --near "Times Square, New York" --category cafe
python $MAPS nearby --near "90210" --category pharmacy

# Multiple categories merged into one query
python $MAPS nearby --near "downtown austin" --category restaurant --category bar --limit 10
```

46 个类别：restaurant、cafe、bar、hospital、pharmacy、hotel、guest_house、
camp_site、supermarket、atm、gas_station、parking、museum、park、school、
university、bank、police、fire_station、library、airport、train_station、
bus_stop、church、mosque、synagogue、dentist、doctor、cinema、theatre、gym、
swimming_pool、post_office、convenience_store、bakery、bookshop、laundry、
car_wash、car_rental、bicycle_rental、taxi、veterinary、zoo、playground、
stadium、nightclub。

每条结果包含：`name`、`address`、`lat`/`lon`、`distance_m`、
`maps_url`（可点击的 Google Maps 链接）、`directions_url`（从搜索点出发的 Google Maps
导航链接），以及可用时的扩展标签 ——
`cuisine`、`hours`（opening_hours）、`phone`、`website`。

### distance — 行程距离与时间

```bash
python $MAPS distance "Paris" --to "Lyon"
python $MAPS distance "New York" --to "Boston" --mode driving
python $MAPS distance "Big Ben" --to "Tower Bridge" --mode walking
```

模式：driving（默认）、walking、cycling。返回道路距离、历时，
以及用于对比的直线距离。

### directions — 逐步导航

```bash
python $MAPS directions "Eiffel Tower" --to "Louvre Museum" --mode walking
python $MAPS directions "JFK Airport" --to "Times Square" --mode driving
```

返回带编号的步骤，包含指令、距离、历时、道路名称，以及
机动类型（turn、depart、arrive 等）。

### timezone — 坐标对应的时区

```bash
python $MAPS timezone 48.8584 2.2945
python $MAPS timezone 35.6762 139.6503
```

返回时区名称、UTC 偏移量与当前本地时间。

### area — 某地点的边界框与面积

```bash
python $MAPS area "Manhattan, New York"
python $MAPS area "London"
```

返回边界框坐标、以 km 为单位的宽/高，以及近似面积。
可作为 bbox 命令的输入。

### bbox — 在边界框内检索

```bash
python $MAPS bbox 40.75 -74.00 40.77 -73.98 restaurant --limit 20
```

在地理矩形范围内查找 POI。先使用 `area` 获取
命名地点的边界框坐标。

## 处理 Telegram 位置图钉

当用户发送位置图钉时，消息中包含 `latitude:` 与
`longitude:` 字段。提取这些字段并直接传给 `nearby`：

```bash
# User sent a pin at 36.17, -115.14 and asked "find cafes nearby"
python $MAPS nearby 36.17 -115.14 cafe --radius 1500
```

以编号列表呈现结果，包含名称、距离与
`maps_url` 字段，以便用户在聊天中点击链接打开。对于“现在
营业吗？”这类问题，检查 `hours` 字段；若缺失或不明确，用 `web_search` 核实，
因为 OSM 的营业时间由社区维护，并不总是
最新。

## 工作流示例

**“找斗兽场附近的意大利餐厅”：**
1. `nearby --near "Colosseum Rome" --category restaurant --radius 500`
   —— 一条命令，自动地理编码

**“他们发送的这个位置图钉附近有什么？”：**
1. 从 Telegram 消息中提取 lat/lon
2. `nearby LAT LON cafe --radius 1500`

**“从酒店到会议中心怎么走？”：**
1. `directions "Hotel Name" --to "Conference Center" --mode walking`

**“西雅图市中心有哪些餐厅？”：**
1. `area "Downtown Seattle"` → 获取边界框
2. `bbox S W N E restaurant --limit 30`

## 常见陷阱

- Nominatim 服务条款：最大 1 请求/秒（脚本自动处理）
- `nearby` 需要 lat/lon 或 `--near "<address>"` —— 两者之一
- OSRM 的路径覆盖在欧洲与北美表现最佳
- Overpass API 在高峰时段可能较慢；脚本会自动
  在镜像之间回退（overpass-api.de → overpass.kumi.systems）
- `distance` 与 `directions` 使用 `--to` 标志指定目的地（非位置参数）
- 若仅提供邮编在全球范围内结果有歧义，请补充国家/州信息

## 验证

```bash
python ~/.hermes/skills/maps/scripts/maps_client.py search "Statue of Liberty"
# Should return lat ~40.689, lon ~-74.044

python ~/.hermes/skills/maps/scripts/maps_client.py nearby --near "Times Square" --category restaurant --limit 3
# Should return a list of restaurants within ~500m of Times Square
```
