# data source: https://apps.nationalmap.gov/downloader/

import pandas as pd
import geopandas as gpd 

min_lat, min_lon = 38.19292206355076, -121.84108229071622
max_lat, max_lon = 38.976211633282404, -120.79699424782184

def elevation_to_grid(grid):
	#these files were downloaded as .tif, then I used QGIS to convert to .xyz and then to .csv 
	data = pd.concat([pd.read_csv('usgs_1_n39w122.csv', delimiter=' ')])

	# get points within our research area
	subset = data[(data['lon'] > min_lon) & (data['lon'] < max_lon) & (data['lat'] > min_lat) & (data['lat'] < max_lat)]
	subset = gpd.GeoDataFrame(subset, geometry=gpd.points_from_xy(subset.lon,subset.lat))

	# project onto our study grid...
	merged = gpd.sjoin_nearest(grid, subset)
	print(merged)

	return merged[['geometry', 'value']]

def create_grid(resolution):
	lons = []
	lats = []
	lon = min_lon - resolution
	while lon < max_lon + resolution:
		lat = min_lat - resolution
		while lat < max_lat + resolution:
			lons.append(lon)
			lats.append(lat)
			lat += resolution
		lon += resolution

	gdf = gpd.GeoDataFrame(geometry=gpd.points_from_xy(lons, lats))
	return gdf

def main():
	grid = create_grid(0.02)
	print(grid)

	grid = elevation_to_grid(grid)

	grid.to_file('sacramento_elevation_grid.json', driver='GeoJSON')

main()
