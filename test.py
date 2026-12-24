import json
from nicegui import ui
import requests

# הכנס כאן את מפתח ה-API שלך באופן מקומי.
# אל תשלח אותו לאף אחד.
API_KEY = "efc33bcc-a9e6-450b-9221-c52c5bf57de3"

m = ui.leaflet(
    center=(31.5, 34.8),
    zoom=8
).classes('w-full h-[600px]')

ui.label('מתכנן מסלולי הליכה').classes('text-2xl')

status = ui.label('לחץ על המפה כדי לבחור נקודת התחלה וסיום')

points = []
markers = []

def set_marker_color(marker, color):
    html = (
        f'<div style="background:{color};'
        'width:18px; height:18px;'
        'border:3px solid white;'
        'border-radius:50%;'
        'box-shadow:0 1px 4px #333;">'
        '</div>'
    )

    icon = (
        'L.divIcon({'
        f'html: {json.dumps(html)},'
        'className: "",'
        'iconSize: [24, 24],'
        'iconAnchor: [12, 12]'
        '})'
    )

    marker.run_method(':setIcon', icon)

def handle_click(e):
    lat = e.args['latlng']['lat']
    lng = e.args['latlng']['lng']

    points.append((lat, lng))

    # אם הייתה נקודה קודמת שסומנה כסיום,
    # הופכים אותה לנקודת ביניים
    if len(markers) >= 2:
        set_marker_color(markers[-1], 'blue')

    marker = m.marker(latlng=(lat, lng))
    markers.append(marker)

    if len(points) == 1:
        set_marker_color(marker, 'green')
    else:
        set_marker_color(marker, 'blue')

    status.set_text(f'נבחרו {len(points)} נקודות')


def calculate_route():
    if len(points) < 2:
        status.set_text('צריך לבחור לפחות שתי נקודות')
        return
    set_marker_color(markers[-1], 'red')

    status.set_text('מחשב מסלול...')

    # GraphHopper מצפה לקואורדינטות בסדר longitude, latitude
    route_points = [[p[1], p[0]] for p in points]

    url = 'https://graphhopper.com/api/1/route'

    data = {
        'profile': 'foot',
        'points': route_points,
        'points_encoded': False,
        'elevation': True,
        'instructions': False,
        'ch.disable': True,
        'custom_model': {
            'distance_influence': 1000
        }
    }

    try:
        response = requests.post(
            url,
            params={'key': API_KEY},
            json=data,
            timeout=30
        )

        response.raise_for_status()

        result = response.json()
        path = result['paths'][0]

        # קבלת הנקודות של המסלול
        coordinates = path['points']['coordinates']

        # המרת הסדר מ-longitude, latitude
        # ל-latitude, longitude עבור Leaflet
        latlngs = [
            (point[1], point[0])
            for point in coordinates
        ]

        # הצגת המסלול על המפה
        m.generic_layer(
            name='polyline',
            args=[
                latlngs,
                {'color': 'blue', 'weight': 5}
            ]
        )

        distance = path['distance'] / 1000

        status.set_text(
            f'המסלול חושב בהצלחה! '
            f'מרחק: {distance:.2f} ק"מ'
        )

    except requests.exceptions.RequestException as error:
        status.set_text(f'שגיאה בחיבור לשרת: {error}')

    except (KeyError, IndexError, ValueError) as error:
        status.set_text(f'שגיאה בתוצאות החישוב: {error}')


m.on('map-click', handle_click)

ui.button(
    'חשב מסלול',
    on_click=calculate_route
)

ui.run()
