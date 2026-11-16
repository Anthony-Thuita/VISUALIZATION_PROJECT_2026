import holoviews as hv
import pandas as pd
import numpy as np

# Initialize HoloViews with the Bokeh backend
hv.extension('bokeh')

def create_bubble_scatter(df, search_term=""):
    """
    Multivariate Bubble Scatter: Poverty Rate vs. Own-Source Revenue.
    Highlights searched/selected counties while keeping other counties visible in context.
    """
    # Create a copy and tag rows that match the search query
    plot_df = df.copy()
    
    if search_term and search_term.strip():
        term = search_term.strip().lower()
        # Create a display column for highlighting
        plot_df['IsSelected'] = plot_df['County'].str.lower().str.contains(term)
    else:
        plot_df['IsSelected'] = True  # If nothing searched, treat all as normal/highlighted

    # Split into background (unselected) and foreground (selected) for layering
    selected_df = plot_df[plot_df['IsSelected'] == True]
    background_df = plot_df[plot_df['IsSelected'] == False]

    # Base scatter for context (unselected counties rendered smaller/dimmer if searching)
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

    # Main scatter (highlighted or all counties)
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

    # Layer background context and main selection together if a search is active
    if bg_scatter is not None:
        return bg_scatter * main_scatter
    return main_scatter

def create_correlation_heatmap(df):
    """
    Correlation matrix heatmap across socio-economic, geographic, and financial indicators.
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
    Scatter plot analyzing Budget Allocation vs Budget Absorption Efficiency,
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