import holoviews as hv
import pandas as pd
import numpy as np

# Initialize HoloViews with the Bokeh backend
hv.extension('bokeh')

def create_bubble_scatter(df):
    """
    Multivariate Bubble Scatter: Poverty Rate vs. Own-Source Revenue,
    sized by Population and colored by Poverty Category.
    """
    scatter = hv.Scatter(
        df, 
        kdims=['PovertyRate'], 
        vdims=['OwnSourceRevenue', 'County', 'Population', 'PovertyCategory', 'PerCapitaRevenue']
    ).opts(
        xlabel="Poverty Rate (%)",
        ylabel="Own-Source Revenue (Million KES)",
        title="Poverty Rate vs. Revenue Performance (Sized by Population)",
        size=hv.dim('Population') / 120000,  # Balanced scaling so bubbles don't overlap into blobs
        color='PovertyCategory',
        cmap='Category10',
        tools=['hover'],
        width=550,
        height=400,
        responsive=False
    )
    return scatter

def create_correlation_heatmap(df):
    """
    Correlation matrix heatmap across socio-economic and financial indicators.
    """
    numeric_df = df.select_dtypes(include=[np.number])
    corr = numeric_df.corr()
    corr_stacked = corr.stack().reset_index()
    corr_stacked.columns = ['Var1', 'Var2', 'Correlation']

    heatmap = hv.HeatMap(corr_stacked).opts(
        xlabel="",
        ylabel="",
        title="Socio-Economic Indicator Correlations",
        cmap='RdBu_r',
        colorbar=True,
        toolbar='below',
        xrotation=45,
        width=500,
        height=400
    )
    return heatmap

def create_efficiency_scatter(df):
    """
    Scatter plot analyzing Budget Allocation vs Budget Absorption Efficiency.
    """
    points = hv.Scatter(
        df, 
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
    return points