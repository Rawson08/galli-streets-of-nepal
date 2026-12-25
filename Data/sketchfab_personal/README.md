# Data/sketchfab_personal/

Optional vehicles under **NonCommercial** licences (CC BY-NC, CC BY-NC-SA). They are **off by default** (`Data/vehicles_config.json` `include_personal: false`) and are **never** in the data pack.

Only the `info.json` attribution records are tracked. To use these vehicles in your own non-commercial build, run `python scripts/setup_content.py sketchfab --personal` with your own Sketchfab token, then set `include_personal: true`. Any modified versions of the NC-SA models must be shared under the same licence.
