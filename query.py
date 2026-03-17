from openaq import OpenAQ
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv()
key=os.environ['OPENAQ_API_KEY']
client = OpenAQ(api_key=key)
import time

# FIXME: define min_lon, min_lat, max_lon, max_lat
min_lat, min_lon = 38.19292206355076, -121.84108229071622
max_lat, max_lon = 38.976211633282404, -120.79699424782184

def get_sensors():
	result = client.locations.list(bbox=(min_lon, min_lat, max_lon, max_lat),parameters_id=2) # filter for PM2.5 availability
	print('retrieved', len(result.results), 'results')

	# get a list of IDs for sensors that: are in the bounding box; have PM2.5 data

	sensors = []
	for r in result.results:
		sensor_id = [s.id for s in r.sensors if s.parameter.id==2][0]
		sensor_lon, sensor_lat = r.coordinates.longitude, r.coordinates.latitude
		date_first = result.results[0].datetime_first.local[0:10]
		sensors.append({'id': sensor_id, 'lon': sensor_lon, 'lat': sensor_lat, 'date_first': date_first})

	return sensors

def get_measurements(sensors):
	data = []

	limit = 1000 # maximum query limit 

	for sensor in sensors:
		print('retrieving for ', sensor['id'])
		page_num = 1
		results = True
		while results:
			print('page', page_num)
			m = client.measurements.list(sensors_id=sensor['id'], data="days", limit=limit, page=page_num)
			if len(m.results) == 0:
				results = False
			else:
				df = pd.json_normalize(m.dict()['results'])
				df = df[['value', 'period.datetime_from.local']]
				df['sensor'] = sensor['id']
				df['lon'] = sensor['lon']
				df['lat'] = sensor['lat']
				data.append(df)
				page_num += 1
			time.sleep(2)

	data = pd.concat(data)

	return data

def query():
	sensors = get_sensors()

	results = get_measurements(sensors)
	client.close()
	return results

	