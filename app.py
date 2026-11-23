import socket

import panel as pn
import param
from src.data_prep import load_and_prep_data
from src.plots import (
    create_bubble_scatter,
    create_geographic_map,
    create_correlation_heatmap,
    create_efficiency_scatter
)

# Initialize Panel extension
pn.extension(design='material', sizing_mode='stretch_width')


def find_available_port(start_port=5007, max_attempts=20):
    """Return the first free local port, or 0 to let the OS pick one."""
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                sock.bind(('127.0.0.1', port))
                return port
            except OSError:
                continue
    return 0

class CountyDashboard(param.Parameterized):
    poverty_filter = param.Selector(default='All', objects=['All', 'Low Poverty', 'Moderate Poverty', 'High Poverty'])
    county_search = param.String(default='', label="Search or Select County")
    
    def __init__(self, **params):
        super().__init__(**params)
        self.df = load_and_prep_data()
        self.county_names = sorted(self.df['County'].dropna().unique().tolist())

    @pn.depends('poverty_filter', 'county_search')
    def view(self):
        if self.county_search and self.county_search.strip() in ('All', 'All Counties'):
            self.county_search = ''

        # 1. Unfiltered dataset for context backgrounds in plots
        dff_context = self.df.copy()
        if self.poverty_filter != 'All':
            dff_context = dff_context[dff_context['PovertyCategory'] == self.poverty_filter]

        search_term = self.county_search.strip() if self.county_search and self.county_search.strip() not in ('All', 'All Counties') else ''

        # 2. Generate all four visualizations (3 core techniques + the geographic map)
        p1 = create_bubble_scatter(dff_context, search_term)
        def select_county_from_map(county):
            self.county_search = county

        p_map = create_geographic_map(self.df, search_term, select_county_from_map)
        p2 = create_correlation_heatmap(dff_context)
        p3 = create_efficiency_scatter(dff_context, search_term)

        # 3. Filtering logic specifically for the Inspector card & stats
        dff_inspect = dff_context.copy()
        if search_term:
            dff_inspect = dff_inspect[dff_inspect['County'].str.lower().str.contains(search_term.lower())]

        # County Inspector Card
        inspector_content = "### 🔍 County Inspector\n*Type or pick a county name from the sidebar to highlight and inspect its specific metrics.*"
        if len(dff_inspect) == 1:
            row = dff_inspect.iloc[0]
            inspector_content = f"""
            ### 📍 Inspector: {row['County']} County
- **Population:** {int(row['Population']):,}
- **Land Area:** {row['Land Area (Sq. Km)']:,} Sq. Km
- **Population Density:** {row['Population Density (No. per Sq. Km)']:,} per Sq. Km
- **Poverty Rate:** {row['PovertyRate']:.1f}% ({row['PovertyCategory']})
- **Own-Source Revenue:** KES {row['OwnSourceRevenue']:.2f}M
- **Budget Absorption:** {row['BudgetAbsorptionEfficiency']:.1f}%
            """
        elif len(dff_inspect) == 0:
            inspector_content = "### ⚠️ No counties match your search filter."
        else:
            inspector_content = f"### 📍 Multiple Counties Matched ({len(dff_inspect)} found)\n*Showing highlighted context across the dashboard.*"

        county_inspector = pn.pane.Markdown(
            inspector_content,
            styles={
                'padding': '15px',
                'border-radius': '8px',
                'border': '1px solid rgba(128, 128, 128, 0.3)'
            }
        )
        map_row = pn.Row(
            p_map,
            pn.Column(county_inspector, width=320),
            sizing_mode='stretch_width'
        )
        analysis_row = pn.Row(p1, p3)
        insights_row = pn.Row(p2, pn.pane.Markdown("""
            ### Analytical Insights & Exploration
- **Multi-Perspective Visualization:** Combines multivariate bubble analysis, fiscal efficiency tracking, correlation matrices, and a literal geographic map of Kenya.
- **Contextual Highlighting:** Searched counties are highlighted prominently against the backdrop of all other regional units rather than disappearing.
            """))
        
        return pn.Column(
            "## 🇰🇪 Kenya County Socio-Economic & Fiscal Intelligence Dashboard",
            "Explore county boundaries and major towns on a zoomable map. Hover for details or tap a county to inspect its metrics.",
            map_row,
            analysis_row,
            insights_row,
            sizing_mode='stretch_width'
        )

def main():
    dashboard_instance = CountyDashboard()

    search_input = pn.widgets.AutocompleteInput.from_param(
        dashboard_instance.param.county_search,
        options=['All Counties'] + dashboard_instance.county_names,
        placeholder="Type to search counties...",
        case_sensitive=False,
        min_characters=0,
        search_strategy="includes",
        restrict=False
    )

    app = pn.template.FastListTemplate(
        title="Kenya County Insights Dashboard",
        sidebar=[
            "### Controls",
            search_input,
            dashboard_instance.param.poverty_filter,
            "\n---",
            "**Project Module:** Advanced Data Visualization\n\n**Library:** PyViz (Panel / HoloViews)"
        ],
        main=[dashboard_instance.view],
        accent="#1f77b4"
    )
    return app

if __name__ == '__main__':
    for port in (find_available_port(), 0):
        try:
            pn.serve(main, port=port, show=True, autoreload=False)
            break
        except OSError:
            continue
else:
    app = main()
    app.servable()