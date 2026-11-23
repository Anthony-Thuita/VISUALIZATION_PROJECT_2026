import colorsys
import json
from pathlib import Path

import holoviews as hv
import panel as pn
import pandas as pd
import numpy as np
from bokeh.models import (
    ColumnDataSource,
    CustomJS,
    HoverTool,
    LabelSet,
    TapTool,
    WMTSTileSource,
)
from bokeh.plotting import figure

# Initialize HoloViews with the Bokeh backend
hv.extension('bokeh')

def create_bubble_scatter(df, search_term=""):
    """
    1. Multivariate Bubble Scatter: Poverty Rate vs. Own-Source Revenue.
    Highlights searched/selected counties while keeping other counties visible in context.
    """
    plot_df = df.copy()
    
    if search_term and search_term.strip():
        term = search_term.strip().lower()
        plot_df['IsSelected'] = plot_df['County'].str.lower().str.contains(term)
    else:
        plot_df['IsSelected'] = True

    selected_df = plot_df[plot_df['IsSelected'] == True]
    background_df = plot_df[plot_df['IsSelected'] == False]

    bg_scatter = hv.Scatter(
        background_df, 
        kdims=['PovertyRate'], 
        vdims=['OwnSourceRevenue', 'County', 'Population', 'PovertyCategory', 'PerCapitaRevenue']
    ).opts(
        size=6,
        color='lightgray',
        alpha=0.5,
        tools=['hover']
    ) if not background_df.empty else None

    main_scatter = hv.Scatter(
        selected_df, 
        kdims=['PovertyRate'], 
        vdims=['OwnSourceRevenue', 'County', 'Population', 'PovertyCategory', 'PerCapitaRevenue']
    ).opts(
        xlabel="Poverty Rate (%)",
        ylabel="Own-Source Revenue (Million KES)",
        title="County Poverty vs. Revenue (Highlighted Search & Context)",
        size=hv.dim('Population') / 120000,
        color='PovertyCategory' if not search_term else 'County',
        cmap='Category10',
        tools=['hover'],
        width=550,
        height=400,
        responsive=False
    )

    if bg_scatter is not None:
        return bg_scatter * main_scatter
    return main_scatter

def create_correlation_heatmap(df):
    """
    2. Correlation Matrix Heatmap across socio-economic, geographic, and financial indicators.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    corr = numeric_df.corr()
    corr_stacked = corr.stack().reset_index()
    corr_stacked.columns = ['Var1', 'Var2', 'Correlation']

    heatmap = hv.HeatMap(corr_stacked).opts(
        xlabel="",
        ylabel="",
        title="Socio-Economic & Geographic Correlations",
        cmap='RdBu_r',
        colorbar=True,
        toolbar='below',
        xrotation=45,
        width=500,
        height=400
    )
    return heatmap

def create_efficiency_scatter(df, search_term=""):
    """
    3. Efficiency Scatter Plot analyzing Budget Allocation vs Budget Absorption Efficiency,
    highlighting the selected county against a dimmed background when a search is active.
    """
    plot_df = df.copy()

    if search_term and search_term.strip():
        term = search_term.strip().lower()
        plot_df['IsSelected'] = plot_df['County'].str.lower().str.contains(term)
    else:
        plot_df['IsSelected'] = True

    selected_df = plot_df[plot_df['IsSelected'] == True]
    background_df = plot_df[plot_df['IsSelected'] == False]

    bg_scatter = hv.Scatter(
        background_df,
        kdims=['BudgetAllocation'],
        vdims=['BudgetAbsorptionEfficiency', 'County', 'PerCapitaRevenue']
    ).opts(
        size=6,
        color='lightgray',
        alpha=0.5,
        tools=['hover']
    ) if not background_df.empty else None

    main_scatter = hv.Scatter(
        selected_df,
        kdims=['BudgetAllocation'],
        vdims=['BudgetAbsorptionEfficiency', 'County', 'PerCapitaRevenue']
    ).opts(
        xlabel="Total Budget Allocation",
        ylabel="Budget Absorption Efficiency (%)",
        title="Budget Allocation vs. Absorption Efficiency",
        color='PerCapitaRevenue',
        cmap='Viridis',
        size=9,
        tools=['hover'],
        width=550,
        height=400,
        colorbar=True
    )

    if bg_scatter is not None:
        return bg_scatter * main_scatter
    return main_scatter

def create_geographic_map(df, search_term="", on_county_tap=None):
    """Build an interactive, county-boundary map with city and town layers."""
    data_path = Path(__file__).resolve().parents[1] / "data" / "kenya_counties.geojson"
    with data_path.open(encoding="utf-8") as file:
        geojson = json.load(file)
    outline_path = data_path.with_name("kenya_outline.geojson")
    with outline_path.open(encoding="utf-8") as file:
        outline = json.load(file)["features"][0]["geometry"]

    county_data = df.set_index("County").to_dict(orient="index")
    features = geojson["features"]
    county_names = [
        "Tharaka-Nithi" if feature["properties"]["shapeName"] == "Tharaka"
        else feature["properties"]["shapeName"]
        for feature in features
    ]
    county_metrics = [county_data.get(name, {}) for name in county_names]

    def project_ring(ring):
        longitudes, latitudes = zip(*ring)
        longitude = np.asarray(longitudes, dtype=float)
        latitude = np.radians(np.clip(np.asarray(latitudes, dtype=float), -85.05112878, 85.05112878))
        return (
            (6378137.0 * np.radians(longitude)).tolist(),
            (6378137.0 * np.log(np.tan(np.pi / 4 + latitude / 2))).tolist(),
        )

    xs, ys, center_x, center_y = [], [], [], []
    for feature in features:
        geometry = feature["geometry"]
        polygons = [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]
        county_xs, county_ys, all_x, all_y = [], [], [], []
        for polygon in polygons:
            polygon_xs, polygon_ys = [], []
            for ring in polygon:
                ring_x, ring_y = project_ring(ring)
                polygon_xs.append(ring_x)
                polygon_ys.append(ring_y)
                if not polygon_xs[:-1]:
                    all_x.extend(ring_x[:-1])
                    all_y.extend(ring_y[:-1])
            county_xs.append(polygon_xs)
            county_ys.append(polygon_ys)
        xs.append(county_xs)
        ys.append(county_ys)
        center_x.append(float(np.mean(all_x)))
        center_y.append(float(np.mean(all_y)))

    term = search_term.strip().casefold()
    initial_selection = [
        term in name.casefold() for name in county_names
    ] if term else [False] * len(county_names)
    county_colors = [
        "#" + "".join(
            f"{round(channel * 255):02x}"
            for channel in colorsys.hsv_to_rgb(index / len(county_names), 0.68, 0.95)
        )
        for index in range(len(county_names))
    ]
    selected_color = [
        county_colors[index] if selected else "#d7e7ec"
        for index, selected in enumerate(initial_selection)
    ]
    source = ColumnDataSource(data={
        "xs": xs,
        "ys": ys,
        "name": county_names,
        "fill": selected_color,
        "highlight": county_colors,
        "population": [row.get("Population", 0) for row in county_metrics],
        "area": [row.get("Land Area (Sq. Km)", 0) for row in county_metrics],
        "poverty": [row.get("PovertyRate", 0) for row in county_metrics],
        "revenue": [row.get("OwnSourceRevenue", 0) for row in county_metrics],
        "density": [row.get("Population Density (No. per Sq. Km)", 0) for row in county_metrics],
    })
    center_source = ColumnDataSource(data={"x": center_x, "y": center_y, "name": county_names})
    county_labels = LabelSet(
        x="x", y="y", text="name", source=center_source,
        text_font_size="8pt", text_color="#18323d",
        text_align="center", text_baseline="middle",
        text_font_style="bold",
    )

    towns_path = data_path.with_name("kenya_towns.json")
    with towns_path.open(encoding="utf-8") as file:
        towns = json.load(file)
    town_longitudes = np.asarray([town["longitude"] for town in towns])
    town_latitudes = np.radians(np.clip(
        [town["latitude"] for town in towns], -85.05112878, 85.05112878
    ))
    town_x = 6378137.0 * np.radians(town_longitudes)
    town_y = 6378137.0 * np.log(np.tan(np.pi / 4 + town_latitudes / 2))
    town_source = ColumnDataSource(data={
        "x": town_x,
        "y": town_y,
        "name": [town["name"] for town in towns],
        "population": [town["population"] for town in towns],
    })
    town_labels = LabelSet(
        x="x", y="y", text="name", source=town_source,
        x_offset=6, y_offset=4,
        text_font_size="9pt", text_color="#7c2d12",
        text_font_style="bold",
    )

    map_plot = figure(
        x_range=(3700000, 4700000),
        y_range=(-530000, 620000),
        x_axis_type="mercator",
        y_axis_type="mercator",
        height=620,
        sizing_mode="stretch_width",
        tools="pan,wheel_zoom,reset,save,tap",
        toolbar_location="right",
        active_scroll="wheel_zoom",
        match_aspect=True,
        title="Kenya — Counties, Cities & Towns",
    )
    map_plot.add_tile(WMTSTileSource(
        url="https://tile.openstreetmap.org/{Z}/{X}/{Y}.png",
        attribution="© OpenStreetMap contributors",
    ))
    x_min, x_max = map_plot.x_range.start, map_plot.x_range.end
    y_min, y_max = map_plot.y_range.start, map_plot.y_range.end
    mask_x = [[x_min, x_max, x_max, x_min, x_min]]
    mask_y = [[y_min, y_min, y_max, y_max, y_min]]
    outline_polygons = (
        [outline["coordinates"]]
        if outline["type"] == "Polygon"
        else outline["coordinates"]
    )
    for polygon in outline_polygons:
        exterior_x, exterior_y = project_ring(polygon[0])
        mask_x.append(exterior_x[::-1])
        mask_y.append(exterior_y[::-1])
    mask_source = ColumnDataSource(data={"xs": [mask_x], "ys": [mask_y]})
    map_plot.multi_polygons(
        xs="xs", ys="ys", source=mask_source,
        fill_color="#f8fafc", fill_alpha=1,
        line_color="#f8fafc", line_alpha=0,
    )
    county_renderer = map_plot.multi_polygons(
        xs="xs", ys="ys", source=source,
        fill_color="fill", fill_alpha=0.42,
        line_color="#35616d", line_width=1.2,
        hover_fill_color="highlight", hover_fill_alpha=0.72,
        hover_line_color="highlight", hover_line_width=2,
        selection_fill_color="highlight", selection_fill_alpha=0.82,
        selection_line_color="highlight", selection_line_width=2,
        nonselection_fill_alpha=0.3,
    )
    town_renderer = map_plot.scatter(
        x="x", y="y", source=town_source, marker="asterisk",
        size=9, color="#b45309", line_color="white",
    )
    map_plot.add_layout(county_labels)
    map_plot.add_layout(town_labels)
    map_plot.add_tools(HoverTool(
        renderers=[county_renderer],
        tooltips=[
            ("County", "@name"),
            ("Population", "@population{0,0}"),
            ("Area", "@area{0,0} km²"),
            ("Poverty rate", "@poverty{0.0}%"),
            ("Own-source revenue", "KES @revenue{0.0}M"),
        ],
    ))
    map_plot.add_tools(HoverTool(
        renderers=[town_renderer],
        tooltips=[("Town / city", "@name"), ("Population", "@population{0,0}")],
    ))
    tap_tool = map_plot.select_one(TapTool)
    tap_tool.renderers = [county_renderer]

    if on_county_tap is not None:
        def county_selected(attr, old, new):
            if new:
                on_county_tap(county_names[new[-1]])
        source.selected.on_change("indices", county_selected)

    layer_control = pn.widgets.CheckButtonGroup(
        name="Map layers",
        options=["County boundaries", "Cities & towns"],
        value=["County boundaries"],
        button_type="primary",
    )
    town_layer_state = ColumnDataSource(data={"enabled": [False]})
    town_visibility_js = CustomJS(
        args={"labels": town_labels, "x_range": map_plot.x_range, "state": town_layer_state},
        code="""
            const span = Math.abs(x_range.end - x_range.start);
            labels.visible = state.data.enabled[0] && span < 450000;
        """,
    )
    map_plot.x_range.js_on_change("start", town_visibility_js)
    map_plot.x_range.js_on_change("end", town_visibility_js)

    def update_layers(event):
        county_renderer.visible = "County boundaries" in event.new
        town_renderer.visible = "Cities & towns" in event.new
        town_layer_state.data = {"enabled": ["Cities & towns" in event.new]}
        town_labels.visible = (
            "Cities & towns" in event.new
            and abs(map_plot.x_range.end - map_plot.x_range.start) < 450000
        )

    layer_control.param.watch(update_layers, "value")
    map_pane = pn.pane.Bokeh(map_plot, sizing_mode="stretch_width")
    return pn.Column(
        pn.pane.Markdown(
            "**Map layers**  ·  Use the scroll wheel or `+`/`−` to zoom; "
            "hover over a county or town for details.",
            margin=(4, 0, 8, 0),
        ),
        layer_control,
        map_pane,
        pn.pane.Markdown(
            "Map data: county boundaries from geoBoundaries (public domain). "
            "Roads and waterways are shown by © OpenStreetMap contributors.",
            styles={"font-size": "11px", "color": "#64748b"},
            margin=(4, 0, 0, 0),
        ),
        sizing_mode="stretch_width",
    )