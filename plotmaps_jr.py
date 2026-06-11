import os
import numpy as np
import scipy.stats as st
import matplotlib.pyplot as plt
from PIL import Image
from netCDF4 import Dataset
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from mpl_toolkits.basemap import Basemap , maskoceans
from matplotlib.colors import ListedColormap, BoundaryNorm
import warnings
warnings.filterwarnings("ignore")


def plotmap(data, lat, lon, **kwargs):

    """
    => Parâmetros obrigatórios:
      :param data:          = matriz a ser plotada (np.array 2d)
      :param lat:           = pontos da grade na latitude (np.array) (-90:90)
      :param lon:           = pontos da grade na longitude (np.array) (-180:180)

      => Parâmetros opcionais:
      resol: (string)
          c = resolução muito baixa
          l = resolução baixa
          i = resolução intermediária (padrão)
          h = resolução alta
          f = resolução muito alta
      maptype       = Tipo do mapa: fillc, fill e shaded (padrão) (string)
      fig_name      = Nome da figura: 'my_picture.png' (padrão) (string)
      fig_title     = Título da figura: 'My Title' (padrão) (string)
      xlabel        = Título do eixo x: (string)

      barloc        = Posição da paleta: 'bellow' ou 'right' (padrão) (string)
      barinf        = Se a paleta tende a infinito: 'both', 'max', 'min' ou 'neither' (padrão) (string)
      ocean_mask    = Mascara sobre o oceano: 1 ou 0 (padrão) (inteiro)
      dstk          = String ou lista com o nome do shape(s) para fazer o destaque
      parallels     = Range e intervalo das paralelas do globo:
                      Ex.: np.arange(-90., 91., 10.) (padrão) (np.array)
      meridians     = Range e intervalo dos meridianos do globo:
                      Ex.: np.arange(-160., 161., 10.) (padrão) (np.array)
      dirshapefile  = Diretório onde encontra-se o shape a ser plotado. (string)
      shapefile     = Arquivo do tipo shape a ser plotado no mapa. (string)
                      O padrão é o shape 'world' disponível nesse pacote.
      latsouthpoint = ponto mais ao sul   (float)
      latnorthpoint = ponto mais ao norte (float)
      lonwestpoint  = ponto mais ao oeste (float)
      loneastpoint  = ponto mais ao leste (float)
      barlevs       = Níveis da paleta de cores (list)
      barcolor      = Cores em hexadecimal da paleta de cores (list)

    """

    # TODO: http://stackoverflow.com/a/7172970

    maptype = kwargs.get('maptype', 'shade')

    fig_name = kwargs.get('fig_name', 'my_picture.png')

    fig_title = kwargs.get('fig_title', False)
    fig_title_fs = kwargs.get('fig_title_fs', 12)
    fig_title_ff = kwargs.get('fig_title_ff', 'monospace')
    fig_title_weight = kwargs.get('fig_title_weight', 'normal')

    barloc = kwargs.get('barloc', 'right')
    barinf = kwargs.get('barinf', 'neither')
    barpad = kwargs.get('barpad', '8%')

    ocean_mask = kwargs.get('ocean_mask', 0)  # TODO: rever esta opção.
    resol = kwargs.get('resol', 'c')

    parallels = kwargs.get('parallels', np.arange(-90., 91., 5.))
    meridians = kwargs.get('meridians', np.arange(-160., 161., 5.))

    dstk = kwargs.get('dstk', False)
    pfct_shape = kwargs.get('pfct_shape', True)
    extra_shapes = kwargs.get('extra_shapes', None)             # type: list. Ex: extra_shapes = ['/home/user/shape1', '/home/user/shape2']
    extra_shapes_local = kwargs.get('extra_shapes_local', None) # type: list. Ex: extra_shapes_local = ['ceara', 'piaui', 'maranhao']

    barlevs = kwargs.get('barlevs', 0) #np.linspace(np.min(data),
                         #np.max(data), 10))

    barcolor = kwargs.get('barcolor', ('#000092', '#0000ED', '#0031FF',
                                       '#0059FF', '#0081FF', '#00A5FF',
                                       '#00CDFF', '#2CFFCA', '#6DFF8A',
                                       '#8AFF6D', '#CAFF2C', '#EBFF0C',
                                       '#FFB900', '#FF7300', '#FF2900',
                                       '#BF0000', '#920000'))
    barcolor = barcolor[::-1]

    latsouthpoint = kwargs.get('latsouthpoint', np.nanmin(lat) + 1)
    latnorthpoint = kwargs.get('latnorthpoint', np.nanmax(lat))
    lonwestpoint = kwargs.get('lonwestpoint', np.min(lon) + 1)
    loneastpoint = kwargs.get('loneastpoint', np.max(lon))

    dpi = kwargs.get('dpi', 200)

    pltsize = kwargs.get('pltsize', (10, 8))
    pltshow = kwargs.get('pltshow', False)

    set_bad_data_color = kwargs.get('set_bad_data_color', None)  # use hex color string

    xlabel = kwargs.get('xlabel', False)
    xlabel_fs = kwargs.get('xlabel_fs', 12)
    xlabel_ff = kwargs.get('xlabel_ff', 'monospace')
    xlabel_labelpad = kwargs.get('xlabel_labelpad', 20)
    xlabel_weight = kwargs.get('xlabel_weight', 'normal')

    # local_dir = os.path.dirname(__file__)
    #local_dir = "/home/modelagem/utils/pfct-0.1.60/pfct"
    local_dir = "/usr/local/lib/python3.12/site-packages/pfct-2024.6.18.2-py3.12.egg/pfct/"

    shapes_default = os.listdir("{0}/shp".format(local_dir))
    shapes_default = [shape for shape in shapes_default if ".shp" in shape]
    shapes_default = [shape.split(".shp")[0] for shape in shapes_default]

    boldfonts = kwargs.pop('boldfonts', False)

    if boldfonts:
        plt.rcParams["font.weight"] = "bold"
        plt.rcParams["axes.labelweight"] = "bold"

    # verifica se o dado é 2d
    if data.ndim != 2:
        msg_error = f'data deve ser 2d.\nNumero atual de dims: {data.ndim}'
        raise SystemError(msg_error)

    fig = plt.figure(figsize=(pltsize))

    mymap = Basemap(projection='cyl', llcrnrlat=latsouthpoint,
                    urcrnrlat=latnorthpoint, llcrnrlon=lonwestpoint,
                    urcrnrlon=loneastpoint, resolution=resol,
                    suppress_ticks=True)

    mymap.drawmeridians(meridians, labels=[0, 0, 0, 1],
                        linewidth=0.0001, fontsize=8)

    mymap.drawparallels(parallels, labels=[1, 0, 0, 0],
                        linewidth=0.0001, fontsize=8)

    if maptype == 'shade':
        deltalat = np.mean(np.diff(lat)) / 2.
        deltalon = np.mean(np.diff(lon)) / 2.
        lat = lat - deltalat
        lon = lon - deltalon

    lons, lats = np.meshgrid(lon, lat)

    x, y = mymap(lons, lats)


    if barinf == 'both':
        my_cmap = ListedColormap(barcolor[1:-1])
        my_cmap.set_over(barcolor[-1])
        my_cmap.set_under(barcolor[0])
    elif barinf == 'max':
        my_cmap = ListedColormap(barcolor[:-1])
        my_cmap.set_over(barcolor[-1])
    elif barinf == 'min':
        my_cmap = ListedColormap(barcolor[1:])
        my_cmap.set_under(barcolor[0])
    elif barinf == 'neither':
        my_cmap = ListedColormap(barcolor)
    else:
        raise SystemError('Use: neither, both, min, max para barinfo!')

    # raise SystemExit('saindo...')

    norm = BoundaryNorm(barlevs, ncolors=my_cmap.N, clip=False)

    if maptype == 'shade':

        cs = plt.pcolormesh(x, y, data, cmap=my_cmap, norm=norm)

        # Plot 11 contour intervals
        # Ref: http://schubert.atmos.colostate.edu/~cslocum/netcdf_example.html
        # cs = plt.pcolormesh(x, y, data, 11, cmap=plt.cm.Spectral_r)

    elif maptype == 'fill':

        cs = plt.contourf(x, y, data, levels=barlevs, extend=barinf,
                          latlon=True, norm=norm, cmap=my_cmap)

    elif maptype == 'fillc':

        plt.rcParams['contour.negative_linestyle'] = 'solid'

        cs = plt.contourf(x, y, data, levels=barlevs, extend=barinf,
                          latlon=True, norm=norm, cmap=my_cmap)

        cs = plt.contour(x, y, data, levels=barlevs, colors='k',
                         linewidths=0.001)

        plt.clabel(cs, inline=True, inline_spacing=2, fontsize=7.,
                   fmt='%1.1f')

    elif maptype == 'contour':

        plt.rcParams['contour.negative_linestyle'] = 'solid'

        cs = plt.contour(x, y, data, levels=barlevs, colors='k', linewidths=0.5)

        plt.clabel(cs, inline=True, inline_spacing=2, fontsize=7., fmt='%1.1f')

    else:

        msg_error = 'Use: shade, fill or fillc para o tipo de mapa (maptype)!'
        raise SystemError(msg_error)

    if maptype == 'shade' or maptype == 'fill':

        bar = mymap.colorbar(cs, location=barloc, spacing='uniform',
                             ticks=barlevs, extendfrac='auto',
                             extend=barinf, pad=barpad)

        bar.ax.tick_params(labelsize=8)

    # suptitle: add a centered title to the figure
    # https://matplotlib.org/3.1.1/tutorials/text/text_intro.html
    if fig_title:
        # plt.suptitle(fig_title,
        plt.title(fig_title,
                  fontsize=fig_title_fs,
                  weight=fig_title_weight,
                  fontweight='bold')
                  # fontfamily=fig_title_ff,

    if xlabel:
        plt.xlabel(xlabel,
                   fontsize=xlabel_fs,
                   labelpad=xlabel_labelpad,
                   weight=xlabel_weight)
                   # fontfamily=xlabel_ff,

    # if pfct_shape:
        # dirshapefile, shapefile = '/shp/world_countries', 'world_countries' # brazil
        # mymap.readshapefile(local_dir + dirshapefile, shapefile,
        #                     drawbounds=True, linewidth=.5, color='k')

    if extra_shapes:
        for shp in extra_shapes:
            shp_name = os.path.splitext(shp)[0]
            shp_basename = os.path.basename(shp_name)
            mymap.readshapefile(shp_name, shp_basename,
                                drawbounds=True,
                                linewidth=.5, color='k')

    if extra_shapes_local:
        for shp in extra_shapes_local:
            dirshapefile, shapefile = '/shp/' + shp, shp
            mymap.readshapefile(local_dir + dirshapefile, shapefile,
                                drawbounds=True, linewidth=.5, color='k')
        # Ex: extra_shapes_local = ['ceara', 'piaui', 'maranhao']


    if ocean_mask:
        # font: https://stackoverflow.com/questions/13796315/
        # plot-only-on-continent-in-matplotlib/13811775

        x0, x1 = plt.xlim()
        y0, y1 = plt.ylim()
        map_edges = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])

        # getting all polygons used to draw the coastlines of the map
        mymap.readshapefile(local_dir + '/shp/world_countries',
                            'world_countries', drawbounds = True)

        polys = mymap.world_countries

        # combining with map edges
        polys = [map_edges] + polys[:]

        # creating a PathPatch
        codes = [[Path.MOVETO] + [Path.LINETO for p in p[1:]] for p in polys]

        polys_lin = [v for p in polys for v in p]
        codes_lin = [cdg for cdgs in codes for cdg in cdgs]
        path = Path(polys_lin, codes_lin)
        patch = PathPatch(path, facecolor='white', lw=0)

        # masking the data:
        plt.gca().add_patch(patch)

    # clip region
    if dstk:

        if isinstance(dstk, str):
            dstk = [dstk]

        x0, x1 = plt.xlim()
        y0, y1 = plt.ylim()
        map_edges = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])

        polys = [map_edges]

        for shps in dstk:
            shp_name = os.path.splitext(shps)[0]
            shp_basename = os.path.basename(shp_name)
            
            
            if shp_basename in shapes_default:
                
                shp_name = "{0}/shp/{1}".format(local_dir, shp_basename)
                

            mymap.readshapefile(shp_name, shp_basename, drawbounds=True)

            polys = polys + getattr(mymap, shp_basename)

        # creating a PathPatch
        codes = [[Path.MOVETO] + [Path.LINETO for p in p[1:]] for p in polys]

        polys_lin = [v for p in polys for v in p]
        codes_lin = [cdg for cdgs in codes for cdg in cdgs]
        path = Path(polys_lin, codes_lin)
        patch = PathPatch(path, facecolor='white', lw=0)

        #print(patch)
        #exit()

        # masking the data:
        plt.gca().add_patch(patch)

    if set_bad_data_color:
        my_cmap.set_bad(set_bad_data_color)

    if pltshow:
        plt.show()
    
    plt.savefig(fig_name, bbox_inches='tight', dpi=dpi)
    #plt.savefig(fig_name)

    plt.close()
