# #############################################################################
# Overview of earthquakes and eruptions
# -----------------------------------------------------------------------------
# History
# - Created: 2024/04/07
# - Updated: 2024/04/23 - Improve coding style
# - Updated: 2025/03/28 - Reorganize folder, rewrite code
# - Updated: 2025/03/29 - Introduce dictionary for events
# - Updated: 2025/07/31 - Polish code, highlight XKS epicentral distance range
# - Updated: 2026/08/17 - Add list of earthquakes to overview plot
# - Updated: 2026/12/14 - Convert dictionary of events to file
# -----------------------------------------------------------------------------
# Versions
# - PyGMT 0.16.0 - 0.18.0 -> https://www.pygmt.org
# - GMT 6.5.0 - 6.6.0 -> https://www.generic-mapping-tools.org
# -----------------------------------------------------------------------------
# Contact
# - Author: Yvonne Fröhlich
# - ORCID: https://orcid.org/0000-0002-8566-0619
# - GitHub: https://github.com/yvonnefroehlich/gmt-pygmt-plotting
# #############################################################################


import pandas as pd
import pygmt as gmt

# -----------------------------------------------------------------------------
# General stuff
# -----------------------------------------------------------------------------
# >>> Adjust for your needs <<<
add_list = True  # True | False
dpi_png = 360  # Resolution of output PNG
fig_name = "00_overview_events_BFO"  # Name of output figure
if add_list == True:
    fig_name = f"{fig_name}_list"

# Paths
path_in = "01_in_data"
path_out = "02_out_figs"

# File name for plate boundaries after Bird 2003
data_pb = "plate_boundaries_Bird_2003.txt"

# Recording station, here Black Forest Observatory BFO
name_sta = "BFO"
lon_sta = 8.33
lat_sta = 48.33

# Load file with events
df_events = pd.read_csv(f"{path_in}/list_events.txt", sep="\t")

# Only events with separate map; index = event_id - 1
if add_list == False:
    df_events = df_events[(df_events.index < 12) | (df_events.index == 13)]

# -----------------------------------------------------------------------------
# Colors
color_sta = "255/215/0"
color_hl = "255/90/0"  # highlight -> orange
color_pb = "216.750/82.875/24.990"  # plate boundaries -> dark orange
color_sl = "darkgray"  # shorelines
color_nb = "gray50"  # national borders
color_land = "gray90"
color_water = "steelblue"

# Standards
font = "7p"
clearance_std = "0.1c+tO"

# -----------------------------------------------------------------------------
# Region and projections
map_size = 10  # centimeters

# Epicentral distance plot
epi_min = 90  # degrees
epi_max = 150
epi_plot = 160
center_lon = lon_sta
center_lat = lat_sta
center_coord = {"x": center_lon, "y": center_lat}

proj_epi = f"E{center_lon}/{center_lat}/{epi_plot}/{map_size}c"
proj_rob = f"N{map_size}c"
proj_used = proj_epi

size2dist = map_size / epi_plot


# %%
# -----------------------------------------------------------------------------
# Create epicentral distance plot
# -----------------------------------------------------------------------------
fig = gmt.Figure()
fig.basemap(region="d", projection=proj_used, frame=True)

# Plot shorelines
fig.coast(land=color_land, shorelines=f"1/0.1p,{color_sl}", borders=f"1/0.1p,{color_nb}")

# Plot plate boundaries
fig.plot(data=f"{path_in}/{data_pb}", pen=f"0.3p,{color_pb}")

# -----------------------------------------------------------------------------
# Epicentral distance range for XKS phases
fig.plot(
    style=f"w{epi_min * size2dist}/0/360+i{epi_max * size2dist}",
    fill=f"{color_sta}@90",
    **center_coord,
)

for epi_limit in [epi_min, epi_max]:

    # Circles
    fig.plot(style=f"E-{epi_limit * 2}+d", pen=f"1p,{color_sta},4_2", **center_coord)

    # Annotations
    fig.text(
        text=f"{epi_limit}@.",  # degree sign in GMT
        offset=f"0c/-{epi_limit * size2dist / 2}c",
        font=font,
        fill="white@30",
        pen=f"0.5p,{color_sta}",
        clearance=clearance_std,
        **center_coord,
    )

# -----------------------------------------------------------------------------
# Plot epicenters
df_eqs = df_events[df_events["event_type"] == "earthquake"]
fig.plot(
    x=df_eqs.lon,
    y=df_eqs.lat,
    style=f"k{path_in}/earthquake.def/0.7c",
    fill=color_hl,
    pen=color_hl,
)

# Plot volcanos
df_erp = df_events[df_events["event_type"] == "eruption"]
fig.plot(
    x=df_erp.lon,
    y=df_erp.lat,
    style="kvolcano/0.4c",
    fill=color_hl,
    pen="0.1p,black",
)

# Plot landslides
if add_list == True:
    df_ls = df_events[df_events["event_type"] == "landslide"]
    fig.plot(
        x=df_ls.lon,
        y=df_ls.lat,
        style=f"k{path_in}/landslide.def/0.4c",
        fill=color_hl,
        pen="0.1p,black",
    )

# -----------------------------------------------------------------------------
# Plot recording station
fig.plot(style="i0.4c", fill=color_sta, pen="0.3p,black", **center_coord)

# Add label for recording station
fig.text(
    text=name_sta,
    justify="MC",
    offset="0c/0.4c",
    font=font,
    fill="white@30",
    pen=f"0.7p,{color_sta}",
    clearance=clearance_std,
    **center_coord,
)

# -----------------------------------------------------------------------------
# Add labels for event ID
fig.text(
    text=df_events["event_id"],
    x=df_events["lon"],
    y=df_events["lat"],
    justify="MC",
    offset="0c/-0.3c",
    font="4.5p,1",
    fill="white@30",
    pen=f"0.1p,{color_hl}",
    clearance="0.05c+tO",
)

# -----------------------------------------------------------------------------
# Add list of earthquakes to explain numbers
if add_list == True:

    args_list = {"position": "RT", "justify": "ML", "no_clip": True}

    for i_event in range(0, len(df_events)):

        yoffset = -0.2 + (-0.5 * i_event)

        for text, xoffset, font in zip(
            ["event_id", "location", "magnitude", "depth", "date"],
            [0.5, 1.4, 3.7, 6, 8],
            ["8p,1", "8p", "8p", "8p", "8p"],
        ):

            fig.text(
                text=df_events[text][i_event],
                offset=(xoffset, yoffset),
                font=font,
                **args_list,
            )

# -----------------------------------------------------------------------------
# Show and save
fig.show()  # method="external")
# for ext in ["png"]:  # , "pdf", "eps"]:
#     transparent = False
#     if ext == "png" and add_list == False:
#         transparent = True
#     fig.savefig(fname=f"{path_out}/{fig_name}.{ext}", dpi=dpi_png, transparent=transparent)
print(fig_name)
