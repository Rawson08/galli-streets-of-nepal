# Credits: FABDEM terrain variant (Butwal)

This folder holds the same terrain grids as `map_data/terrain`: the same file names, shapes, spacing, affine and bounds. They were rebuilt from a bare-earth DEM instead of ALOS AW3D30. The `package\` subfolder holds the matching vector package (roads, buildings, water and so on), with every z rebased to this terrain.

## Terrain source (separate credit, licence differs from the rest of the game)

**FABDEM V1-2** (Forest And Buildings removed Copernicus DEM), tile N27E083, 1 arc-second (~30 m), EGM2008.

- Hawker, L., Uhe, P., Paulo, L., Sosa, J., Savage, J., Sampson, C., Neal, J. (2022). *A 30 m global map of elevation with forests and buildings removed.* Environmental Research Letters 17, 024016. https://doi.org/10.1088/1748-9326/ac4d4f
- Data: University of Bristol, https://data.bris.ac.uk/data/dataset/s5hqmjcdj8yo2ibzi9b4ew3sn
- Licence: **CC BY-NC-SA 4.0**, https://creativecommons.org/licenses/by-nc-sa/4.0/. This means:
  - non-commercial use only;
  - you must give attribution;
  - derivatives such as these grids must be shared under the same licence.

  This is a personal, not-for-sale project, so the licence is acceptable. A commercial release needs a licence from Fathom (fabdem@fathom.global), or a switch back to Copernicus GLO-30 with a de-bump filter.
- FABDEM is derived from the Copernicus DEM GLO-30: © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA.

**ALOS World 3D – 30m (AW3D30), © JAXA** is still used in the Siddhababa gorge and a few steep valleys, where FABDEM sits more than 12 m above ALOS because of Copernicus radar layover. See `package\fabdem_gorge_weight_20m.npy`.

**OpenStreetMap contributors** (ODbL 1.0) supply the river and water polygons, the road seeds and the channel lines, as in the main package.

## How it was built
The script is `package\_patched_build_package.py`. It is generated from `pipeline/butwal/build_package.py` by the session script `build_variant.py fabdem`, and the original file is not modified. It changes four things:
- **Bare earth:** FABDEM is cubic-resampled to the 20 m working grid. It gets a light Gaussian blur (σ 15 m, or σ 30 m on the flat Terai plain), then cubic upsampling to 1 m and 4 m. The ALOS de-roofing and the 3 m forest offset are dropped, because FABDEM is already bare.
- **River anchors:** each anchor is shifted by FABDEM's section minimum minus ALOS's (-1.6, -1.4, +1.0, -1.0 and +2.8 m). The bridge anchor stays at `bridge_ref - 8`, and the gorge anchors keep their ALOS values.
  - The water surface is that profile minus 0.7 m on the OSM-based west-half low-flow strip. Canal water is the bed plus 0.4 m. The water masks come from the same OSM polygons as before.
- **Khola and canal bed reference:** it is clipped to within ±2 m of the bare DEM. This removes the ~60 m deep slot at about (-1230, 900).
- **Vertical datum:** EGM2008 is left as it is. The difference from EGM96 is under about 1 m here.
