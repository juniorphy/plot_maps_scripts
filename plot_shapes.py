import folium
import geopandas as gpd

def main():
    # Create a map centered around Brazil
    map_brazil = folium.Map(location=[-4.2, -39.5], zoom_start=10)
    acude = gpd.read_file('CE_Municipios_2022/CE_Municipios_2022.shp')
    taua = ceara_mun[ceara_mun['NM_MUN'].str.upper() == 'TAUÁ']
    
    points = postos #

    # Add custom Mapbox tiles to the map
    folium.TileLayer('Esri', attr='Tiles &copy; Esri').add_to(map_brazil)
    for ip,point in enumerate(points):
        folium.Marker(location=point, popup=f'Posto {ip +1}').add_to(map_brazil)

    folium.Marker((-6.28763, -40.38196), popup='Casa Observador', icon=folium.Icon(color='green', icon='cloud')).add_to(map_brazil)
    folium.GeoJson(taua).add_to(map_brazil)

    # Save the map as an HTML file
    map_brazil.save('/Users/ryanreynolds/taua_map.html')

if __name__ == "__main__":
    main()

