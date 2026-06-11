import folium
import geopandas as gpd

def main():
    # Create a map centered around Brazil
    map_brazil = folium.Map(location=[-6.19865, -40.72148], zoom_start=10)

    # Add points to the map
    postos = [ 
    (-6.006417, -40.299722),
    (-6.146250, -40.392528),
    (-5.867528, -40.575639),
    (-5.846778, -40.478667),
    (-5.839944, -40.210500),
    (-5.548333, -40.070083),
    (-5.881028, -39.949694),
    (-5.963917, -39.897417),
    (-5.910583, -40.253944),
    (-5.967000, -40.116694),
    (-5.912667, -40.411806),
    (-5.780528, -40.178417),
    (-5.751472, -40.132222),
    (-6.233000, -40.350000),
    (-5.754722, -40.335833)]

    cod_postos = [142, 177, 178,179, 180, 181, 182, 236, 386, 555, 560, 643, 649, 709, 729 ]

    ceara_mun = gpd.read_file('CE_Municipios_2022/CE_Municipios_2022.shp')
    taua = ceara_mun[ceara_mun['NM_MUN'].str.upper() == 'TAUÁ']
    
    points = postos #

    # Add custom Mapbox tiles to the map
    folium.TileLayer('Esri', attr='Tiles &copy; Esri').add_to(map_brazil)
    for ip,point in enumerate(points):
        folium.Marker(location=point, popup=f'Posto - {cod_postos[ip]}').add_to(map_brazil)

    folium.Marker((-6.28763, -40.38196), popup='Casa Observador', icon=folium.Icon(color='green', icon='cloud')).add_to(map_brazil)
    folium.GeoJson(taua).add_to(map_brazil)

    # Save the map as an HTML file
    map_brazil.save('/Users/ryanreynolds/taua_map.html')

if __name__ == "__main__":
    main()

