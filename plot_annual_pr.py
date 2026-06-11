
import warnings
warnings.filterwarnings("ignore", category=RuntimeWarning, module="xarray.backends.plugins")
warnings.filterwarnings("ignore", message="A NumPy version >=1.23.5 and <2.3.0 is required for this version of SciPy")
from time import sleep 
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import geopandas as gpd
import rioxarray
from matplotlib.colors import ListedColormap
from shapely.geometry import box
import geobr  # IBGE boundaries
from plotmaps_jr import plotmap as pm
from PIL import Image

# -----------------------------
# 1) PATHS & CONFIG
# -----------------------------
nc_path = "pr_daily_funceme_obs_19730101_20251104_kriging_valid_rain.nc"  # NetCDF (mm/day)
var_name = "pr"
municipios_shp = "CE_Municipios_2022/CE_Municipios_2022.shp"              # Ceará municipalities

period_start = "1991-01-01"
period_end   = "2020-12-31"

# Class boundaries (mm/year)
levs = np.array([700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1600])

# Discrete red->blue colormap with distinct under/over colors
n_bins = len(levs) - 1
base = plt.get_cmap("RdYlBu", n_bins + 2)     # +2 samples for under/over
bin_colors = [base(i) for i in range(1, n_bins + 1)]
cmap = ListedColormap(bin_colors)
cmap.set_under(base(0))                       # deep red for <600
cmap.set_over(base(n_bins + 1))               # deep blue for >1500


# -----------------------------
# 2) LOAD & PROCESS PRECIP
# -----------------------------
ds = xr.open_dataset(nc_path, engine="netcdf4")
da = ds[var_name]  # mm/day
if not np.issubdtype(da.time.dtype, np.datetime64):
    ds = xr.decode_cf(ds); da = ds[var_name]
da = da.sel(time=slice(period_start, period_end))


annual_total = da.resample(time="YS").sum("time")
clim_mean_annual = annual_total.mean("time")

# Coordinate names
lat_name = "lat" if "lat" in clim_mean_annual.coords else "latitude"
lon_name = "lon" if "lon" in clim_mean_annual.coords else "longitude"

lat = clim_mean_annual[lat_name].values
lon = clim_mean_annual[lon_name].values

ff = '/usr/local/lib/python3.12/site-packages/pfct-2024.6.18.2-py3.12.egg/pfct/utils/'

foreground = Image.open(ff+'FUNCEME_LOGO.png')
foreground = foreground.resize((200,170)) #, Image.ANTIALIAS)

pm(clim_mean_annual.values,lat,lon,barlevs=levs,cmap=cmap,fig_name="ceara_mean_annual_precip_1991_2020.png",
        fig_title="Precipitação Média Anual (mm/ano) — 1991–2020", dstk="ceara", maptype='fill',
        barinf = "both",latsouthpoint=-8, latnorthpoint=-2, lonwestpoint=-42, loneastpoint=-37.,
        dpi=200,parallels=np.arange(-90, 90, 1),
        meridians=np.arange(-180, 180, 1),
        barloc='right', extra_shapes=[f"{ff}/../shp/{ss}" for ss in ["ceara_municipios"]]
        )

try:
    background = Image.open("ceara_mean_annual_precip_1991_2020.png")
except:
    sleep(2)
    background = Image.open("ceara_mean_annual_precip_1991_2020.png")
background.paste(foreground, (880, 160), foreground)
background.save("ceara_mean_annual_precip_1991_2020.png", optimize=True, quality=95)

exit()