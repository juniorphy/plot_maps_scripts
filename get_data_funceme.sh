#!/bin/bash



dt=`date -v-0d +'%Y%m%d'`
echo $dt

#rm -fv *daily_funceme_*.asc

wget http://www5.funceme.br/web/storage/obs/dashes/data/daily/funceme/estado/asc/postos_daily_funceme_obs_19730101_${dt}_thiessen_ceara.asc -O postos_daily_funceme_obs_19730101_recente_thiessen_ceara.asc



wget http://www5.funceme.br/web/storage/obs/dashes/data/daily/funceme/estado/asc/pr_daily_funceme_obs_19730101_${dt}_thiessen_ceara.asc -O pr_daily_funceme_obs_19730101_recente_thiessen_ceara.asc

wget http://www5.funceme.br/web/storage/obs/dashes/data/monthly/funceme/estado/asc/pr_monthly_funceme_obs_19730131_20260630_thiessen_ceara.asc  -O pr_monthly_funceme_obs_19730101_recente_thiessen_ceara.asc

exit 1


#wget http://www5.funceme.br/web/storage/obs/interpolation_kriging_funceme_valid_rain/data/pr_daily_funceme_19730101_${dt}.asc -O pr_daily_funceme_19730101_recente.asc

wget http://www5.funceme.br/web/storage/obs/interpolation_kriging_funceme_valid_rain/nc_data/pr_daily_funceme_obs_19730101_${dt}_kriging_valid_rain.nc -O pr_daily_funceme_obs_19730101_recente_kriging_valid_rain.nc

exit 1


if [ ! -d regiao_hidro ] ; then 
   mkdir regiao_hidro
fi


for basin in acarau alto_jaguaribe baixo_jaguaribe medio_jaguaribe banabuiu coreau curu litoral metropolitana salgado serra_da_ibiapaba sertoes_do_crateus ; do

dateend="20260430"

wget http://www5.funceme.br/web/storage/obs/dashes/data/monthly/funceme/regiao_hidro/asc/pr_monthly_funceme_obs_19730131_20260430_thiessen_${basin}.asc -O regiao_hidro/pr_monthly_funceme_obs_19730101_${dateend}_thiessen_${basin}.asc

#wget http://www5.funceme.br/web/storage/obs/dashes/data/monthly/funceme/regiao_hidro/asc/pr_monthly_funceme_obs_19730101_${dateend}_thiessen_${basin}.asc -O regiao_hidro/pr_monthly_funceme_obs_19730101_${dateend}_thiessen_${basin}.asc
done 
