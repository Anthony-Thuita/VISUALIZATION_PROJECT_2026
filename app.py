import panel as pn
import param
from src.data_prep import load_and_prep_data
from src.plots import create_bubble_scatter, create_correlation_heatmap, create_efficiency_scatter

# Initialize Panel extension
pn.extension(design='material', sizing_mode='stretch_width')

class CountyDashboard(param.Parameterized):
    poverty_filter = param.Selector(default='All', objects=['All', 'Low Poverty', 'Moderate Poverty', 'High Poverty'])
    county_search = param.String(default='', label="Search County (e.g. Nairobi)")
    
    def __init__(self, **params):
        super().__init__(**params)
        self.df = load_and_prep_data()

    @pn.depends('poverty_filter', 'county_search')
    def view(self):
        # Filtering logic for poverty bracket & search input
        dff = self.df.copy()
        if self.poverty_filter != 'All':
            dff = dff[dff['PovertyCategory'] == self.poverty_filter]
            
        if self.county_search.strip():
            search_term = self.county_search.strip().lower()
            dff = dff[dff['County'].str.lower().str.contains(search_term)]

        # Generate advanced plots based on filtered data
        p1 = create_bubble_scatter(dff)
        p2 = create_correlation_heatmap(dff)
        p3 = create_efficiency_scatter(dff)

        # County Inspector Card (Shows quick stats if a specific county matches)
        inspector_content = "### 🔍 County Inspector\n*Type a county name in the sidebar to inspect its specific metrics.*"
        if len(dff) == 1:
            row = dff.iloc[0]
            inspector_content = f"""
            ### 📍 Inspector: {row['County']} County
            * **Population:** {int(row['Population']):,}
            * **Poverty Rate:** {row['PovertyRate']:.1f}% ({row['PovertyCategory']})
            * **Own-Source Revenue:** KES {row['OwnSourceRevenue']:.2f}M
            * **Budget Absorption:** {row['BudgetAbsorptionEfficiency']:.1f}%
            """
        elif len(dff) == 0:
            inspector_content = "### ⚠️ No counties match your search filter."

        row1 = pn.Row(p1, p3)
        row2 = pn.Row(p2, pn.Column(
            pn.pane.Markdown(
                inspector_content, 
                styles={'border':'1px solid rgba (128, 128, 128, 0.3)', 
                        'padding': '15px',
                        'border-radius': '8px'}
            ),
            pn.pane.Markdown("""
            ### Analytical Insights & Exploration
            * **Multivariate Analysis:** Contrasts poverty rates against revenue performance, sized by population weight.
            * **Cross-Filtering & Search:** Use the dropdown or text search on the left to dynamically isolate counties across all views.
            """)
        ))
        
        return pn.Column(
            "## 🇰🇪 Kenya County Socio-Economic & Fiscal Intelligence Dashboard",
            "Explore county-level financial capacity, budget efficiency, and socio-economic distributions.",
            row1,
            row2
        )

def main():
    dashboard_instance = CountyDashboard()

    app = pn.template.FastListTemplate(
        title="Kenya County Insights Dashboard",
        sidebar=[
            "### Controls",
            pn.widgets.AutocompleteInput.from_param(
                dashboard_instance.param.county_search,
                options=sorted(dashboard_instance.df["County"].dropna().unique().tolist()),
                placeholder="Start typing a county name...",
                min_characters=1,
                case_sensitive=False,
                search_strategy="includes",
                restrict=False,
            ),
            dashboard_instance.param.poverty_filter,
            "\n---",
            "**Project Module:** Advanced Data Visualization\n\n**Library:** PyViz (Panel / HoloViews)"
        ],
        main=[dashboard_instance.view],
        accent="#1f77b4"
    )
    return app

if __name__ == '__main__':
    # Changed port to 5007 to avoid port-in-use conflicts
    pn.serve(main, port=5007, show=True, autoreload=True)
else:
    app = main()
    app.servable()