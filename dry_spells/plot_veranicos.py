import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from sqlalchemy import create_engine
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.patches import Path, PathPatch
import geopandas as gpd
from matplotlib.colors import Normalize
from matplotlib.colorbar import ColorbarBase

periods = {
            'JFMA':{'initial':'2025-01-01','final':'2025-04-30'},
            'FMAM':{'initial':'2025-02-01','final':'2025-05-31'},
            'JFMAM':{'initial':'2025-01-01','final':'2025-05-30'}
}


graus = {
        'grau1':'3 a 5 dias', 
        'grau2':'6 a 10 dias',
        'grau3':'Acima de 10 dias'
}

fig, ax = plt.subplots(3, 3, figsize=(12, 13.5), subplot_kw={'projection': ccrs.PlateCarree()})


# Create a colormap and normalization for the legend
cmap = matplotlib.cm.YlOrBr
norm = Normalize(vmin=0, vmax=12)

for p, period in enumerate(periods):
    gdf = gpd.read_file(f'veranicos_{period}.gpkg')
    
    for g, grau in enumerate(graus):
        gdf.plot(grau, ax=ax[p, g], legend=False, cmap=cmap, edgecolor='black', vmin=0, vmax=12)
        ax[p, g].set_title(f'{graus[grau]} ({period})', fontsize=16)
        ax[p, g].set_extent([-41.8, -36.9, -8.2, -2.4], crs=ccrs.PlateCarree())  # Adjust extent as needed
        ax[p, g].set_ylim(-8.2, -2.4)
        ax[p, g].set_xlim(-41.8, -36.9)
        ax[p, g].set_xticks([-41.5, -39.5, -37.5])
        ax[p, g].set_xticklabels(['{}°W'.format(i) for i in [-41.5, -39.5, -37.5]], fontsize=10)
        ax[p, g].set_yticks([-8, -6, -4, -2])
        ax[p, g].set_yticklabels(['{}°S'.format(i) for i in [-8, -6, -4, -2]], fontsize=10)
        # ax[p, g].set_xlabel('Longitude', fontsize=12)
        # ax[p, g].set_ylabel('Latitude', fontsize=12)

# Add a single colorbar on the right side of the figure
cbar_ax = fig.add_axes([0.92, 0.15, 0.02, 0.7])  # [left, bottom, width, height]
ColorbarBase(cbar_ax, cmap=cmap, norm=norm, orientation='vertical')
cbar_ax.set_label('Número de Dias')

fig.tight_layout(rect=[0, 0, 0.9, 1])  # Adjust layout to make space for the colorbar
fig.subplots_adjust(hspace=0.2)
fig.savefig('mapa_veranicos.png', dpi=300)

