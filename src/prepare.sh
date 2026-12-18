#!/usr/bin/env bash
set -euo pipefail
mkdir -p data/relief demo/cache media checks
fetch(){
    test -s "$1" && return 0
    curl -fsSL --max-time 156 --retry 4 "$2" -o "$1.tmp" && mv "$1.tmp" "$1"
}
export GDAL_CACHEMAX=180
crs='+proj=eqc +lon_0=118.6 +lat_0=35.1 +lat_ts=35.1 +datum=WGS84 +units=m +no_defs'
warp=(-t_srs "$crs" -te -326500 -620900 326500 620900 -tr 200 200 -overwrite)
relief(){
  for x in $(seq 419 429); do
    for y in $(seq 192 212); do
        fetch data/relief/${x}_$y.tif "https://s3.amazonaws.com/elevation-tiles-prod/geotiff/9/$x/$y.tif" &
        while test "$(jobs -rp|wc -l)" -ge 8; do wait -n; done
    done
  done
  wait
  test "$(ls data/relief/*.tif|wc -l)" = 231
  gdalbuildvrt -q -overwrite data/h.vrt data/relief/*.tif
  gdalwarp -q "${warp[@]}" -ot Float32 -r average data/h.vrt data/d.tif
}
relief &
pid=$!
for x in 110 120; do
    for y in 30 40 50; do
        fetch "data/o${x}_$y.tif" "https://storage.googleapis.com/global-surface-water/downloads2021/occurrence/occurrence_${x}E_${y}Nv1_4_2021.tif" &
    done
done
for job in $(jobs -rp); do if [[ "$job" != "$pid" ]];then wait "$job";fi; done
test "$(ls data/o*.tif|wc -l)" = 6
gdalbuildvrt -q -overwrite -srcnodata 255 data/o.vrt data/o*.tif
gdalwarp -q "${warp[@]}" -r average -srcnodata 255 -dstnodata 0 -ot Byte data/o.vrt data/w.tif
gdalwarp -q -t_srs "$crs" -te -326500 -620900 326500 620900 -tr 50 50 -overwrite -r average -srcnodata 255 -dstnodata 0 -ot Byte -co COMPRESS=DEFLATE data/o.vrt data/w50.tif
fetch data/land.zip https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip
ogr2ogr -overwrite -f GPKG -nlt PROMOTE_TO_MULTI -t_srs "$crs" -clipsrc 114 29 123 41 data/coast.gpkg /vsizip/$PWD/data/land.zip
gdal_rasterize -q -burn 0 -init 1 -ot Byte -te -326500 -620900 326500 620900 -tr 200 200 data/coast.gpkg data/sea.tif
wait "$pid"
if test -f src/inputs.sha256;then sha256sum --check --quiet src/inputs.sha256;else sha256sum data/land.zip data/o*.tif data/relief/*.tif > data/inputs.sha256;fi
