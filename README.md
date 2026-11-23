# 🇰🇪 Kenya County Socio-Economic & Fiscal Intelligence Dashboard

An advanced, interactive web-based data visualization and analytics dashboard built for exploring Kenya's county-level census, socio-economic, and fiscal performance metrics. Designed to fulfill advanced PyViz and interactive data visualization project requirements.

---

## 🚀 Key Features

* **Multivariate Bubble Scatter (Poverty vs. Revenue):** Contrasts local poverty rates against own-source revenue performance, with bubble sizing weighted by population and color-coded by poverty brackets.
* **Fiscal Efficiency Analysis:** Evaluates budget allocation against absorption efficiency (%) with per-capita revenue color mapping.
* **Socio-Economic Correlation Matrix:** Computes and displays statistical Pearson correlations across all numeric indicators to flag systemic macroeconomic drivers.
* **Interactive Kenya Map:** Zoom through all 47 county boundaries and 331 populated places; toggle map layers, hover for details, and tap a county to sync the dashboard search and inspector.
* **Autocomplete Search Inspector:** Instantly search or select any Kenyan county to pull up a live analytical card displaying exact population, poverty rate, revenue, and absorption metrics.
* **Dynamic Cross-Filtering:** Filter the entire dashboard by poverty category to isolate specific socioeconomic segments across all charts simultaneously.
* **Theme Support:** Fully responsive layout with a togglable dark/light mode engine.

---

## 🛠️ Tech Stack

* **Language:** Python 3.9+
* **UI & Layout Framework:** Panel (`FastListTemplate`)
* **Visualization Engine:** HoloViews & Bokeh
* **Data Manipulation:** Pandas & NumPy

---

## 📂 Project Structure

```text
Visualization_Kenya_Dashboard/
│
├── src/
│   ├── data_prep.py        # Robust data loading, cleaning, and derived metrics generation
│   └── plots.py            # HoloViews visualization definitions (Bubble scatter, Heatmap, Efficiency)
├── data/
│   ├── kenya_counties.geojson  # Public-domain county boundary geometry
│   ├── kenya_outline.geojson   # Kenya national outline for map clipping
│   └── kenya_towns.json        # GeoNames populated-place locations
│
├── app.py                  # Main Panel application entry point and UI template assembly
├── requirements.txt        # Project dependencies
└── README.md               # Project documentation
```

The map uses county boundaries from [geoBoundaries](https://www.geoboundaries.org/) (public domain), populated-place locations from [GeoNames](https://www.geonames.org/) (CC BY 4.0), and OpenStreetMap tiles (© OpenStreetMap contributors). The tile basemap requires an internet connection.

---

## ⚙️ Installation & Setup

1. **Clone the Repository:**
   ```bash
   git clone https://github.com/your-username/Visualization_Kenya_Dashboard.git
   cd Visualization_Kenya_Dashboard
   ```

2. **Create and Activate a Virtual Environment:**
   ```bash
   python -m venv .venv
   # On Windows:
   .venv\Scripts\activate
   # On macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install panel holoviews bokeh pandas numpy
   ```

4. **Run the Dashboard:**
   ```bash
   python app.py
   ```
   *The dashboard will automatically launch in your default browser at `http://localhost:5007`.*

---

## 📊 Analytical Purpose

This dashboard addresses critical policy questions under Kenya's devolved governance framework:
1. **Financial Self-Reliance:** How does local economic hardship (poverty) impact a county's ability to generate own-source revenue?
2. **Fiscal Execution:** Do larger budget allocations translate to higher budget absorption efficiency?
3. **Macro-Level Trade-offs:** What underlying statistical relationships govern population mass, resource allocation, and poverty distribution?