import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from sqlalchemy import create_engine
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import matplotlib
from matplotlib.patches import Path, PathPatch
import geopandas as gpd


periods = {
            'JFMA':{'initial':'2025-01-01','final':'2025-04-30'},
            'FMAM':{'initial':'2025-02-01','final':'2025-05-31'},
            'JFMAM':{'initial':'2025-01-01','final':'2025-05-30'}
}

for period in periods:

    sql_query  = f'''WITH dry_days AS (
        SELECT 
            mun_nome,
            pme_data,
            pme_valor,
            mun_geom,
            ROW_NUMBER() OVER (PARTITION BY mun_nome ORDER BY pme_data) AS row_num
        FROM pluvio.precipitacao_media
        INNER JOIN adm.municipio 
            ON pme_area = mun_codigo
        WHERE pme_execucao = 1
        AND pme_tipo_area = 4
        AND pme_valor >= 0
        AND mun_uf = 'CE'
        AND pme_data >= '{periods[period]['initial']}'
        AND pme_data <= '{periods[period]['final']}'
    ),
    dry_groups AS (
        SELECT 
            mun_nome,
            pme_data,
            pme_valor,
            mun_geom,
            row_num - ROW_NUMBER() OVER (PARTITION BY mun_nome ORDER BY pme_data) AS grp
        FROM dry_days
        WHERE pme_valor <= 1
    ),
    dry_spells AS (
        SELECT 
            mun_nome,
            mun_geom,
            COUNT(*) AS dry_spell_length
        FROM dry_groups
        GROUP BY mun_nome, mun_geom, grp
    ),
    spell_counts AS (
        SELECT 
            mun_nome,
            COUNT(CASE WHEN dry_spell_length >= 3 AND dry_spell_length <= 5 THEN 1 END) AS grau1,
            COUNT(CASE WHEN dry_spell_length >= 6 AND dry_spell_length <= 10 THEN 1 END) AS grau2,
            COUNT(CASE WHEN dry_spell_length >= 11 THEN 1 END) AS grau3,
            mun_geom
        FROM dry_spells
        GROUP BY mun_nome, mun_geom
    )
    SELECT 
        mun_nome,
        grau1,
        grau2,
        grau3,
        CURRENT_DATE AS data_atual,
        mun_geom
    FROM spell_counts
    ORDER BY mun_nome;
    '''


    # Database connection
    engine = create_engine('postgresql://consulta:funceme@flora.funceme.br:5432/func')

    # Execute the SQL query and load the result into a GeoDataFrame
    gdf = gpd.GeoDataFrame.from_postgis(sql_query, engine, geom_col='mun_geom')
    gdf = gdf[['grau1','grau2','grau3','mun_geom']]

    gdf.to_file(f'veranicos_{period}.gpkg', driver='GPKG')


