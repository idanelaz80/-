from nicegui import ui

m = ui.leaflet(center=(32.08, 34.78), zoom=13)
m.style('height: 880px; width: 100%')

ui.run()