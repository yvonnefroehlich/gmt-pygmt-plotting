# #############################################################################
# Colombia Earthquake on 2026/08/10 at 12:34:28 (UTC)
# https://earthquake.usgs.gov/earthquakes/eventpage/us6000tjl2/executive
# -----------------------------------------------------------------------------
# History
# - Created: 2026/11/26
# - Updated: 2026/12/01 - Prepare for GitHub
# -----------------------------------------------------------------------------
# Versions
# - PyGMT 0.20.0 -> https://www.pygmt.org
# - GMT 6.7.0 -> https://www.generic-mapping-tools.org
# -----------------------------------------------------------------------------
# Contact
# - Author: Yvonne Fröhlich
# - ORCID: https://orcid.org/0000-0002-8566-0619
# - GitHub: https://github.com/yvonnefroehlich/gmt-pygmt-plotting
# #############################################################################


import datetime
import io

import numpy as np
import pandas as pd
import pygmt
from pygmt.params import Box, Position

# %%
# -----------------------------------------------------------------------------
# General stuff
# -----------------------------------------------------------------------------
# >>> Adjust for your needs <<<
fig_name = "14_colombia_earthquake"  # Name of output figure
dpi_png = 360  # Resolution of output PNG
grid_res = "30s"  # Resolution of elevation grid
grid_reg = "g"  # Registration of elevation grid

# -----------------------------------------------------------------------------
# Paths
path_in = "01_in_data"
path_out = "02_out_figs"

# -----------------------------------------------------------------------------
# Define region and projections
lon_min = -85  # degrees East
lon_max = -68
lat_min = -2  # degrees North
lat_max = 15
region = [lon_min, lon_max, lat_min, lat_max]
center_str = f"{(lon_min + lon_max) / 2}/{(lat_min + lat_max) / 2}"
projection_ortho = f"G{center_str}/?"

# -----------------------------------------------------------------------------
# Colors
color_hl = "255/90/0"  # -> orange
# color_pb = "216.750/82.875/24.990"  # plate boundaries -> dark orange
color_pb = "brown"  # plate boundaries
color_water = "gray80"
color_land = "bisque"
color_sl = "gray50"  # shorelines

# -----------------------------------------------------------------------------
# Stuff for scale, legends, colorbars, and insets
box_std = "+gwhite@50+p0.5p,gray30+r2p"
clearance_std = "0.1c+tO"


# %%
# -----------------------------------------------------------------------------
# Data
# -----------------------------------------------------------------------------
# Bird 2003 https://doi.org/10.1029/2001GC000252
file_pb = "plate_boundaries_Bird_2003_MOD.txt"  # with specific segment headers
# file_pb = "boundaries_Hasterok_2022.gmt"

# Earthquake data from USGS FDSN service
df_eq = pd.read_csv(
    f"{path_in}/epi/catalog_usgsfdsn_20260101to20261231_mw3.5to10.csv", sep="\t"
)
for year in range(2016, 2026, 1):
    df_eq_temp = pd.read_csv(
        f"{path_in}/epi/catalog_usgsfdsn_{year}0101to{year}1231_mw3.5to10.csv", sep="\t"
    )
    frames = [df_eq, df_eq_temp]
    df_eq = pd.concat(frames, ignore_index=True)

# Sort descending by magnitude to avoid overplotting
df_eq = df_eq.sort_values(by=["mag"], ascending=False)

# Epicenter
lon_epi = -76.256
lat_epi = 4.860


# %%
# -----------------------------------------------------------------------------
# Make map
# -----------------------------------------------------------------------------
fig = pygmt.Figure()
fig.basemap(region=region, projection="M12c", frame=["WsNe", True])

# -----------------------------------------------------------------------------
# Elevation grid
cmap = "fes"
pygmt.makecpt(cmap=f"SCM/{cmap}", series=[-4500, 5050], transparency=30)
fig.grdimage(grid=f"@earth_relief_{grid_res}_{grid_reg}", cmap=True, shading=True, transparency=30)
fig.colorbar(frame="x+lElevation / m", position="JBL+jML+w5.5c+o0c/-0.85c+h+ml")

# -----------------------------------------------------------------------------
# Length scale
with pygmt.config(FONT="8p"):
    fig.scalebar(
        position=Position("BR", cstype="inside", offset=(4, 0.52)),
        scale_loc=(lat_max + abs(lat_min)) / 2,
        length="200k",
        fancy=True,
        label="km",
        label_alignment="right",
        box=Box(fill="white@50", pen="0.5p,gray30,solid", radius="2.5p"),
    )

# -----------------------------------------------------------------------------
# Plate boundaries and plate names after Bird 2003
fig.plot(data=f"{path_in}/{file_pb}", pen=f"1p,{color_pb},4_2")

plate_names = [
    "Cocos Plate",
    "Nazca Plate",
    "Panama Plate",
    "South American Plate",
    "Caribbean Plate",
    "North Andes Plate",
]
plate_lons = [-84, -80.5, -80.5, -73, -77, -76.7]
plate_lats = [5.5, 4.2, 8.5, 2, 11.8, 2.7]
plate_angles = [90, 50, 0, 50, 20, 50]

fig.text(
    text=plate_names,
    x=plate_lons,
    y=plate_lats,
    angle=plate_angles,
    font="7.5p,1,black",
    fill="bisque@30",
    pen=f"0.4p,{color_pb}",
    clearance=clearance_std,
)

# -----------------------------------------------------------------------------
# Epicenters

# pygmt.makecpt(cmap="SCM/acton", series=[5, 8], reverse=True)
pygmt.makecpt(cmap="SCM/lipari", series=[0, 250], reverse=True)
# pygmt.makecpt(cmap="SCM/navia", series=[0, 250], reverse=True)
# pygmt.makecpt(cmap="SCM/acton", series=[0, 250], reverse=True)
# pygmt.makecpt(
#     cmap="SCM/acton",
#     series=[datetime.date(2016, 1, 1), datetime.date(2026, 12, 31)],
# )

fig.plot(
    x=df_eq["longitude"],
    y=df_eq["latitude"],
    size=np.exp(df_eq["mag"] / 1.7) * 0.008,
    # fill=df_eq["mag"],
    fill=df_eq["depth"],
    # fill=df_eq["time"],
    style="cc",
    pen="0.4p,black",
    cmap=True,
)
fig.colorbar(
    # frame="xa100f10+lmagnitude / km (events 2016 - 2026)",
    frame="xa100f10+lhypocentral depth / km (events 2016 - 2026)",
    # frame="xa100f10+ldate (events 2016 - 2026)",
    position="JBR+jMR+w5.5c+o0c/-0.85c+h+ml",
)

# Legend
mags = [4.0, 5.0, 6.0, 7.0, 7.5]
# mags = [4, 5, 6, 7]
mag_leg = io.StringIO(
    "\n".join(
        f"S 0.3 c {np.exp(mag / 1.7) * 0.008:.2f} white@50 0.6p 0.8 Mw {mag}"
        for mag in mags
    )
)
with pygmt.config(FONT="7.5p,black"):
    fig.legend(spec=mag_leg, box=box_std, position="jBL+jBL+w1.9c/1.9c+o0.1c")

# -----------------------------------------------------------------------------
# Beachball
focal_mechanism = {"strike": 226, "dip": 72, "rake": 33, "magnitude": 7.4}

fig.meca(
    spec=focal_mechanism,
    scale="1c",
    longitude=lon_epi,
    latitude=lat_epi,
    depth=116,
    plot_longitude=-69.5,
    plot_latitude=7.8,
    offset="+p0.4p,black+sa0.4c",
    compression_fill=color_hl,
    extension_fill="white",
    outline="0.8p,black",
)

for text, yoffset in zip(["2026 Aug 10", "Mw 7.4", "hd 116 km"], [1.1, 1.7, 2.25]):
    fig.text(
        text=text,
        x=-69.7,
        y=7.8,
        offset=(0, -yoffset),
        justify="MC",
        font="9p,1,black",
        fill="white@15",
        pen=f"0.7p,{color_hl}",
        clearance=clearance_std,
    )

# -----------------------------------------------------------------------------
# Inset map
with fig.inset(position="jBR+w3c+o0.05c", clearance=0.1):
    pygmt.config(MAP_GRID_PEN="0.01p,gray30")
    fig.basemap(region="g", projection=projection_ortho, frame=0)
    fig.coast(
        area_thresh="50000",
        resolution="c",
        shorelines=color_sl,
        land=color_land,
        water=color_water,
    )
    # Plot rectangle at study area
    fig.plot(
        data=[[lon_min, lat_min, lon_max, lat_max]],
        style="r+s",
        pen=f"1p,{color_hl}",
    )
    # Mark epicenter
    fig.plot(x=lon_epi, y=lat_epi, style="a0.17c", fill=color_hl, pen="0.01p,black")

    fig.basemap(frame="g30")

# -----------------------------------------------------------------------------
fig.show()
fig.savefig(fname=f"{path_out}/{fig_name}_{cmap}.png", dpi=dpi_png)
