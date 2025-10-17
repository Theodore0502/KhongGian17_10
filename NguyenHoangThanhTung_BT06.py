import geopandas as gpd
import matplotlib.pyplot as plt

# 1️⃣ Đọc 2 file GeoPackage
buildings = gpd.read_file("data/building_points_helsinki.gpkg")
stops = gpd.read_file("data/pt_stops_helsinki.gpkg")

# ⚙️ Đổi CRS sang hệ chiếu phẳng (ETRS89 / TM35FIN)
buildings = buildings.to_crs(3067)
stops = stops.to_crs(3067)

# 2️⃣ Kiểm tra & đồng bộ hệ tọa độ
if buildings.crs != stops.crs:
    stops = stops.to_crs(buildings.crs)

# 3️⃣ Xác định tên cột của điểm dừng (giả sử có cột 'name' hoặc 'stop_name')
name_col = None
for col in stops.columns:
    if 'name' in col.lower() or 'stop' in col.lower():
        name_col = col
        break

if not name_col:
    raise ValueError("Không tìm thấy cột tên ga trong file pt_stops_helsinki.gpkg")

# 4️⃣ Tìm ga gần nhất cho từng tòa nhà
nearest_stop_names = []
nearest_stop_geoms = []
distances = []

for i, building in buildings.iterrows():
    # Tính khoảng cách giữa tòa nhà này với tất cả ga
    dists = stops.geometry.distance(building.geometry)
    nearest_idx = dists.idxmin()
    nearest_stop = stops.loc[nearest_idx]
    
    nearest_stop_names.append(nearest_stop[name_col])
    nearest_stop_geoms.append(nearest_stop.geometry)
    distances.append(dists.min())

# 5️⃣ Gắn dữ liệu mới vào bảng buildings
buildings["nearest_stop_name"] = nearest_stop_names
buildings["nearest_stop_geom"] = nearest_stop_geoms
buildings["distance_m"] = distances

# 6️⃣ Lưu lại kết quả vào file GeoPackage mới
buildings.to_file("buildings_with_nearest_stop.gpkg", layer="buildings_with_stop", driver="GPKG")

# 7️⃣ Hiển thị bản đồ kết quả
fig, ax = plt.subplots(figsize=(10,10))
buildings.plot(ax=ax, color='skyblue', markersize=5, label='Buildings')
stops.plot(ax=ax, color='red', markersize=15, label='PT Stops')

# Vẽ đường nối giữa tòa nhà và ga gần nhất
for i, row in buildings.iterrows():
    bx, by = row.geometry.x, row.geometry.y
    sx, sy = row["nearest_stop_geom"].x, row["nearest_stop_geom"].y
    plt.plot([bx, sx], [by, sy], color='gray', linewidth=0.5, linestyle='--')

plt.title("Bản đồ ga công cộng gần nhất cho từng tòa nhà (Helsinki)")
plt.legend()
plt.show()
