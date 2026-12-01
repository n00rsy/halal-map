import json
import os
from datetime import datetime

from gmaps_driver import GmapsDriver
from hfsaa import Hfsaa
from hms import Hms

GMAPS_API_KEY = os.getenv('GMAPS_API_KEY')
LOCATIONS_FILEPATH = os.getenv('LOCATIONS_FILEPATH')
GMAPS_CACHE_FILEPATH = os.getenv('GMAPS_CACHE_FILEPATH')


def export_locations(locations, filename):
    timestamp = datetime.now()
    current_date = timestamp.strftime("%b %d, %Y")
    data = {
        "timestamp": int(timestamp.timestamp()),
        "updated": current_date,
        "places": locations
    }
    with open(filename, 'w') as json_file:
        json.dump(data, json_file)


def get_all_resturaunts():
    hms_resturaunts = Hms().get_all_resturaunts()
    hfsaa_resturaunts = Hfsaa().get_all_resturaunts()

    if len(hms_resturaunts) == 0:
        raise Exception("Error: No HMS resturaunts found!")
    if len(hfsaa_resturaunts) == 0:
        raise Exception("Error: No HFSAA resturaunts found!")
    
    return hms_resturaunts + hfsaa_resturaunts


def process_resturaunts(resturaunts):
    gmaps_driver = GmapsDriver(GMAPS_CACHE_FILEPATH, GMAPS_API_KEY)
    valid_resturaunts = []
    for resturaunt in resturaunts:
        try:
            print(f'processing {resturaunt["name"]}...')
            placeid, lat, lng = gmaps_driver.geocode(resturaunt['name'], resturaunt['address'])
            resturaunt['lat'] = lat
            resturaunt['lng'] = lng
            resturaunt['nav_url'] = gmaps_driver.generate_google_maps_url(resturaunt['address'], placeid)

            valid_resturaunts.append(resturaunt)
        except Exception as e:
            print(e)
    # save cache for next time
    gmaps_driver.write_cache()
    return valid_resturaunts


if __name__ == '__main__':
    resturaunts = get_all_resturaunts()
    print(json.dumps(resturaunts))
    valid_resturaunts = process_resturaunts(resturaunts)
    export_locations(valid_resturaunts, LOCATIONS_FILEPATH)
