import requests
from titlecase import titlecase

# HFSAA's chapter pages (hfsaa.org/<chapter>) embed this locator app in an iframe.
# The app loads every certified location from a single static JSON file.
LOCATOR_DATA_URL = 'https://hfsaa-public-locator.developer-907.workers.dev/locator-data.json'


class Hfsaa:
    def get_all_resturaunts(self):
        print("Getting HFSAA locator data...")
        response = requests.get(LOCATOR_DATA_URL, headers={'User-Agent': 'Mozilla/5.0'}, timeout=60)
        response.raise_for_status()
        entries = response.json()
        print(f"Found {len(entries)} records")

        locations = []
        for entry in entries:
            if entry.get('type') != 'restaurant':
                continue
            if (entry.get('certification_status') or '').strip().lower() != 'certified':
                continue

            city_state_zip = ' '.join(
                p for p in [entry.get('state'), entry.get('zip_code')] if p
            )
            address = ', '.join(
                p.strip() for p in [entry.get('address'), entry.get('city'), city_state_zip] if p and p.strip()
            )

            location = {
                'certification': 'HFSAA',
                'name': titlecase((entry.get('name') or '').strip()),
                'address': address,
                'state': entry.get('state') or '',
            }
            phone = entry.get('storefront_number')
            if phone:
                location['phone'] = phone
            website = entry.get('website_url') or entry.get('delivery_url')
            if website:
                location['website'] = website

            print(location['name'])
            locations.append(location)

        return locations
