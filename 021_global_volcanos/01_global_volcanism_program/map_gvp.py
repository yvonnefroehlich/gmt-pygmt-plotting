# #############################################################################
# Global Volcanism Program (GVP) - Volcanoes of the World 5.4.1
#
# Data in XLS format
# - downloaded from https://volcano.si.edu/
# - converted to CSV
# - last access on 2026/12/15
# -----------------------------------------------------------------------------
# History
# - Created: 2026/12/15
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

import pygmt
import pandas as pd


# %%
# -----------------------------------------------------------------------------
# General stuff
# -----------------------------------------------------------------------------
path_in = "01_in_data"
path_out = "02_out_figs"
dpi_png = 720

color_land ="gray95"
color_water = "white"
color_sl = "gray60"
color_pb ="216.750/82.875/24.990"  # plate boundaries -> dark orange
color_hl = "255/90/0"  # -> orange

box_std = "+gwhite@50+p0.5p,gray30+r2p"


# %%
# -----------------------------------------------------------------------------
# Data
# -----------------------------------------------------------------------------
file_pb = "plate_boundaries_Bird_2003.txt"
df_volc_holo = pd.read_csv(f"{path_in}/GVP_Volcano_List_Holocene_202612150732.csv", sep=";", header=1)
df_volc_plto = pd.read_csv(f"{path_in}/GVP_Volcano_List_Pleistocene_202612150733.csv", sep=";", header=1)

for df_volc in [df_volc_holo, df_volc_plto]:
    df_volc["Volcano Landform"] = df_volc["Volcano Landform"].astype(dtype="category")
    volcano_landforms = list(df_volc["Volcano Landform"].cat.categories)
    # print(volcano_landforms)
# ['Caldera', 'Cluster', 'Composite', 'Minor', 'Minor (Basaltic)', 'Minor (Silicic)', 'Shield']


# %%
# -----------------------------------------------------------------------------
# Make maps
# -----------------------------------------------------------------------------
# >>> Add the region you like <<<
for region, projection, region_str in zip(
    ["g", "d", [-28, -10, 62, 68], [-162, -153, 18, 23]],
    ["N15c", "N15c", "M12c", "M12c"],
    ["global_g", "global_d", "Iceland", "Hawaii"],
):
    
    symbol_size = 0.25  # centimeters
    if region in ["g", "d"]: symbol_size = 0.15
    
    fig = pygmt.Figure()
    
    for df_volc, color, era in zip(
        [df_volc_holo, df_volc_plto],
        ["brown", "darkbrown"],
        ["Holocene", "Pleistocene"],
    ):
            
        fig.basemap(region=region, projection=projection, frame=0)
        fig.coast(shorelines=f"0.1p,{color_sl}", land=color_land, water=color_water)
        
        # Plate boundaries after Bird 2003
        fig.plot(data=f"{path_in}/{file_pb}", pen=f"0.5p,{color_pb}")
    
        # Volcanos
        pygmt.makecpt(cmap="SCM/vik", series=[-5000, 5000])
        fig.plot(
            data=df_volc[["Longitude", "Latitude", "Elevation (m)"]],
            style=f"t{symbol_size}c", 
            pen="0.01p,gray30",
            cmap=True,
        )
        
        # Era
        fig.text(
            text=era, font=f"10p,1,{color_hl}", position="TL", offset=(0.1, -0.2)
        )
        if era == "Holocene":
            fig.colorbar(cmap=True, label="Elevation / m", position="+o0/1.3c+ml+e0.4")
        fig.basemap(frame=True)
        if era == "Holocene":
            fig.shift_origin(yshift="-h-2.5c")
    
    fig.show()
    fig.savefig(fname=f"{path_out}/map_gvp_{region_str}_elevation.png", dpi=dpi_png)
    print(region_str)
