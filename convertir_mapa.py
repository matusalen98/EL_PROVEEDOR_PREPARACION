
from pathlib import Path
import geopandas as gpd
import pandas as pd
from pyrosm import OSM

BASE = Path(__file__).resolve().parent
INPUT = BASE / "buenos_aires.osm.pbf"
OUTPUT = BASE / "public" / "assets" / "map"

OUTPUT.mkdir(parents=True, exist_ok=True)

if not INPUT.exists():
    raise FileNotFoundError(f"No se encuentra el mapa: {INPUT}")

print("Abriendo archivo OpenStreetMap...")
osm = OSM(str(INPUT))

def save_geojson(gdf, filename):
    if gdf is None or gdf.empty:
        print(f"AVISO: capa vacía: {filename}")
        return

    # GeoJSON estándar: coordenadas geográficas WGS84.
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    else:
        gdf = gdf.to_crs("EPSG:4326")

    # Evitar columnas geométricas adicionales.
    gdf = gdf.loc[:, ~gdf.columns.duplicated()]
    gdf.to_file(
        OUTPUT / filename,
        driver="GeoJSON",
        index=False
    )
    print(f"Generado: {filename} ({len(gdf)} elementos)")

print("Procesando calles...")
roads = osm.get_network(network_type="driving")
save_geojson(roads, "roads.geojson")

print("Procesando edificios...")
buildings = osm.get_buildings()
save_geojson(buildings, "buildings.geojson")

print("Procesando usos del suelo...")
landuse = osm.get_landuse()
natural = osm.get_natural()

layers = [
    layer for layer in [landuse, natural]
    if layer is not None and not layer.empty
]

if layers:
    green = gpd.GeoDataFrame(
        pd.concat(layers, ignore_index=True),
        geometry="geometry",
        crs=layers[0].crs
    )
    save_geojson(green, "green_areas.geojson")
else:
    print("AVISO: no se encontraron áreas naturales o de uso del suelo.")

print("Procesando puntos de interés...")
pois = osm.get_pois()
save_geojson(pois, "pois.geojson")

print("\nCONVERSIÓN FINALIZADA")
print(f"Archivos generados en: {OUTPUT}")
