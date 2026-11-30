"""Build a detailed, editable project overview deck for Google Slides import."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from build_presentation import (
    BG,
    GREEN,
    INK,
    LINE,
    MUTED,
    ORANGE,
    PANEL,
    PANEL_ALT,
    Slide,
    add_header,
    inch,
    package_parts,
)


OUTPUT = Path(__file__).with_name("Kenya_County_Project_Overview.pptx")
TOTAL_SLIDES = 11


def footer(slide, page):
    slide.line(0.72, 7.08, 11.9)
    slide.text(0.74, 7.12, 7.7, 0.2, "KENYA COUNTY INSIGHTS  ·  PROJECT OVERVIEW", 8, MUTED)
    slide.text(11.45, 7.1, 1.1, 0.22, f"{page:02d} / {TOTAL_SLIDES:02d}", 9, GREEN, True, "r")


def card(slide, x, y, w, h, title, body, number=None, accent=GREEN, body_size=12):
    slide.rect(x, y, w, h, PANEL, LINE)
    title_y = y + 0.2
    if number:
        slide.text(x + 0.2, title_y, w - 0.4, 0.22, number.upper(), 9, accent, True)
        title_y += 0.32
    slide.text(x + 0.2, title_y, w - 0.4, 0.42, title, 15, INK, True)
    slide.text(x + 0.2, title_y + 0.53, w - 0.4, h - (title_y - y) - 0.64, body, body_size, MUTED)


def slide_one():
    slide = Slide()
    slide.text(0.78, 0.55, 5, 0.35, "●  KENYA COUNTY INSIGHTS", 12, GREEN, True)
    slide.line(0.78, 1.05, 11.78)
    slide.text(0.78, 1.68, 7.5, 0.42, "PROJECT OVERVIEW", 12, ORANGE, True)
    slide.text(0.75, 2.2, 8.5, 1.75, "Explore Kenya,\ncounty by county.", 39, INK, True)
    slide.text(0.8, 4.35, 7.0, 0.92, "An interactive data-visualization dashboard combining county geography, population inputs and exploratory socio-economic and fiscal views.", 17, MUTED)
    slide.circle(9.2, 1.92, 2.6, PANEL_ALT)
    slide.circle(9.52, 2.24, 1.96, BG)
    slide.text(9.55, 2.58, 1.9, 0.92, "47", 46, GREEN, True, "ctr")
    slide.text(9.5, 3.5, 2, 0.35, "COUNTIES", 11, MUTED, True, "ctr")
    slide.text(0.8, 6.46, 7.2, 0.28, "DATA VISUALIZATION  ·  FULL PROJECT WALKTHROUGH", 9, MUTED, True)
    slide.text(11.5, 6.46, 1.0, 0.28, f"01 / {TOTAL_SLIDES:02d}", 9, GREEN, True, "r")
    return slide


def slide_two():
    slide = Slide()
    add_header(slide, "01 · Project overview", "One place to explore county patterns.", "A browser-based dashboard for navigating county geography and comparing indicators.")
    card(slide, 0.75, 2.72, 3.76, 2.45, "Geographic context", "Interactive county boundaries and populated places connect statistics to location.", "01 / MAP")
    card(slide, 4.78, 2.72, 3.76, 2.45, "Comparable views", "Bubble, fiscal and correlation views offer complementary ways to explore the dataset.", "02 / ANALYSIS", ORANGE)
    card(slide, 8.81, 2.72, 3.76, 2.45, "County-level detail", "Search, select and filter counties while keeping national context visible.", "03 / INTERACTION")
    slide.text(0.78, 5.72, 11.8, 0.62, "The project is an exploratory prototype: it demonstrates data preparation, interactive visual design and linked interactions. The demo poverty and fiscal values are not suitable for real-world conclusions.", 14, INK)
    footer(slide, 2)
    return slide


def slide_three():
    slide = Slide()
    add_header(slide, "02 · Questions", "What questions does the dashboard explore?", "The questions shape the views; current synthetic indicators mean some are demonstrations only.")
    items = [
        ("PLACE", "Where do people live?", "How do population, area and density vary across counties and populated places?"),
        ("REVENUE", "How might poverty relate to revenue?", "Compare the displayed poverty rate with county own-source revenue."),
        ("PUBLIC FINANCE", "How do allocations compare?", "Explore budget allocation against the app's displayed absorption proxy."),
        ("SYSTEM PATTERNS", "Which measures move together?", "Use pairwise correlations to scan numeric indicators—not to prove causation."),
    ]
    for i, (label, title, body) in enumerate(items):
        x = 0.75 + (i % 2) * 6.05
        y = 2.72 + (i // 2) * 1.78
        card(slide, x, y, 5.78, 1.5, title, body, label, GREEN if i % 2 == 0 else ORANGE, 11)
    slide.text(0.78, 6.43, 11.5, 0.3, "The poverty/revenue and fiscal questions require authoritative data before they can be answered empirically.", 10, ORANGE, True)
    footer(slide, 3)
    return slide


def slide_four():
    slide = Slide()
    add_header(slide, "03 · Dataset", "Three kinds of data, three different roles.", "Separate source inputs from generated demo fields and map reference layers.")
    card(slide, 0.75, 2.72, 3.76, 2.92, "Current county table", "Runtime data: 47 counties × 10 columns. Four base fields (county, population, area, density) plus six derived/demo fields. The 47-row fallback is currently used.", "EFFECTIVE DATASET", GREEN, 11)
    card(slide, 4.78, 2.72, 3.76, 2.92, "Remote CSV & geography", "GichanaMayaka/Kenya-Dataset CSV: 48 records (47 counties + Kenya total), four fields. Its preamble cites the 2019 census; the default parser misses the headers, so the app falls back. Map: 47 boundaries, 331 places.", "SOURCE / COVERAGE", ORANGE, 10)
    card(slide, 8.81, 2.72, 3.76, 2.92, "Map data & demo fields", "Boundaries: geoBoundaries. Places: GeoNames. Poverty, revenue and allocation are generated by seeded NumPy values—not official records and not AI-generated.", "SOURCES / SYNTHETIC", ORANGE, 11)
    slide.text(0.78, 5.96, 11.5, 0.58, "The three local geography files total about 1.02 MiB. County fill colours distinguish/highlight areas; they do not encode poverty or revenue.", 12, INK)
    footer(slide, 4)
    return slide


def slide_five():
    slide = Slide()
    add_header(slide, "04 · Data preparation", "From raw columns to dashboard measures.", "A small, explicit pipeline cleans the input and derives fields needed for comparison.")
    steps = [
        ("1", "Load", "CSV header preamble is not skipped; the parser misses Population, so runtime uses the embedded fallback."),
        ("2", "Normalize", "Standardize county/column names and parse numeric text."),
        ("3", "Fill gaps", "Fill missing population, area and density values with column medians."),
        ("4", "Derive", "Calculate density when absent; derive per-capita revenue and the demo ratio."),
    ]
    for i, (n, title, body) in enumerate(steps):
        x = 0.75 + i * 3.02
        slide.circle(x + 0.15, 2.86, 0.48, PANEL_ALT)
        slide.text(x + 0.15, 3.0, 0.48, 0.18, n, 10, GREEN, True, "ctr")
        slide.rect(x, 3.52, 2.76, 1.7, PANEL, LINE)
        slide.text(x + 0.18, 3.73, 2.4, 0.35, title, 15, INK, True)
        slide.text(x + 0.18, 4.16, 2.4, 0.8, body, 10, MUTED)
    slide.rect(0.75, 5.62, 11.86, 0.9, "3B3028", ORANGE)
    slide.text(1.0, 5.8, 11.2, 0.5, "Generated measures: poverty = seeded value; revenue = population × seeded factor; allocation = population × seeded factor; “absorption” = generated revenue ÷ generated allocation × 100.", 11, INK)
    footer(slide, 5)
    return slide


def slide_six():
    slide = Slide()
    add_header(slide, "05 · Map & interactions", "Explore place, then inspect a county.", "Map interactions tie geographic features to the county search and inspector.")
    card(slide, 0.75, 2.72, 3.76, 3.1, "What appears on the map", "• 47 county polygons\n• Optional town/city markers and labels\n• OpenStreetMap tile basemap\n• Web Mercator projection aligns the layers", "LAYERS", GREEN, 11)
    card(slide, 4.78, 2.72, 3.76, 3.1, "How to interact", "Pan and zoom. Hover on a county for population, area, poverty and revenue; hover on a place for its name and population. Toggle settlement markers; tap a county to sync the inspector.", "EXPLORE", ORANGE, 11)
    card(slide, 8.81, 2.72, 3.76, 3.1, "How to interpret colour", "County colours separate or highlight polygons. They are not a thematic data scale; do not read them as high or low poverty or revenue.", "IMPORTANT", ORANGE, 11)
    slide.text(0.78, 6.08, 11.5, 0.4, "The static diagrams in this presentation are explanatory; the actual dashboard map is interactive.", 11, MUTED)
    footer(slide, 6)
    return slide


def slide_seven():
    slide = Slide()
    add_header(slide, "06 · Poverty / revenue view", "One bubble represents one county.", "The chart is designed to compare displayed poverty and own-source revenue.")
    slide.rect(0.75, 2.72, 5.1, 3.6, PANEL, LINE)
    slide.text(1.05, 2.98, 4.3, 0.32, "HOW TO READ THE ENCODINGS", 10, GREEN, True)
    slide.text(1.05, 3.48, 4.3, 2.4, "X-axis: poverty rate (%)\nY-axis: own-source revenue (KES millions)\nBubble size: population\nColour: poverty category; with a search active, county identity\nHover: county name, values and category", 13, INK)
    slide.rect(6.18, 2.72, 6.08, 3.6, PANEL, LINE)
    slide.text(6.5, 2.98, 5.3, 0.32, "EXPLORATORY QUESTION", 10, ORANGE, True)
    slide.text(6.5, 3.46, 5.3, 0.92, "Do counties with different displayed poverty rates also differ in displayed own-source revenue?", 19, INK, True)
    slide.text(6.5, 4.7, 5.3, 1.3, "A bubble’s position and size are only as trustworthy as its data. Poverty and revenue here are synthetic demo values, so this chart illustrates the technique rather than a real fiscal relationship.", 12, MUTED)
    footer(slide, 7)
    return slide


def slide_eight():
    slide = Slide()
    add_header(slide, "07 · Fiscal & correlation views", "Compare a proxy—and scan relationships.", "Both views are exploratory and include generated values.")
    card(slide, 0.75, 2.72, 5.78, 3.4, "Budget allocation vs. displayed absorption", "X = generated budget allocation. Y = generated own-source revenue ÷ generated allocation × 100. Colour = per-capita revenue (KES/person).\n\nThis ratio is not official expenditure absorption; do not interpret it as budget execution.", "FISCAL SCATTER", GREEN, 11)
    card(slide, 6.8, 2.72, 5.78, 3.4, "Socio-economic correlation matrix", "Each cell shows Pearson’s r for a pair of numeric columns: +1 is a perfect positive linear association, 0 is no linear association, and −1 is a perfect negative linear association.\n\nCorrelation does not prove causation; synthetic fields can drive apparent patterns.", "HEATMAP", ORANGE, 11)
    footer(slide, 8)
    return slide


def slide_nine():
    slide = Slide()
    add_header(slide, "08 · County inspector", "What does a county’s card mean?", "Search a county or tap its polygon; a single exact match shows the metric card.")
    definitions = [
        ("Population", "Resident count from the county input/fallback."),
        ("Land area", "Square kilometres (km²)."),
        ("Population density", "People per km²; input or population ÷ area."),
        ("Poverty rate", "Illustrative percentage; category: Low ≤30%, Moderate >30–50%, High >50%."),
        ("Own-source revenue", "Illustrative amount shown as KES millions (M = million shillings)."),
        ("Budget absorption", "Illustrative percentage proxy: generated revenue ÷ generated allocation × 100."),
    ]
    for i, (title, body) in enumerate(definitions):
        x = 0.75 + (i % 2) * 6.05
        y = 2.67 + (i // 2) * 1.16
        card(slide, x, y, 5.78, 0.98, title, body, None, GREEN if i < 3 else ORANGE, 10)
    slide.text(0.78, 6.35, 11.6, 0.38, "Partial searches can match several counties; the dashboard highlights matches and reports multiple/no-match states instead of a single-county card.", 10, MUTED)
    footer(slide, 9)
    return slide


def slide_ten():
    slide = Slide()
    add_header(slide, "09 · Technology & AI", "Built with code; AI assisted development.", "AI assistance was part of development, not a runtime analytics feature.")
    card(slide, 0.75, 2.72, 5.78, 3.15, "Programming & visualization techniques", "Python + Panel/Param for the app and controls\nPandas/NumPy for cleaning and derived measures\nHoloViews/Bokeh for interactive charts and map\nPearson correlation for pairwise linear association\nWeb Mercator projection for map/tile alignment\nSearch, filtering, hover, selection and cross-highlighting", "IMPLEMENTED IN CODE", GREEN, 10)
    card(slide, 6.8, 2.72, 5.78, 3.15, "AI's role—and what is not AI", "AI helped write or debug some code during development. The running app does not call an AI or machine-learning model. The metrics are produced by explicit Python transformations; illustrative poverty and fiscal values are generated by a seeded random-number function, not AI.", "DEVELOPMENT ASSISTANCE", ORANGE, 11)
    slide.text(0.78, 6.12, 11.4, 0.4, "AI assistance ≠ AI-generated data or AI-powered dashboard.", 13, GREEN, True)
    footer(slide, 10)
    return slide


def slide_eleven():
    slide = Slide()
    add_header(slide, "10 · Takeaways & next steps", "A strong exploration prototype needs real evidence.", "The project demonstrates how interactive design can help people navigate and compare county data.")
    card(slide, 0.75, 2.72, 3.76, 2.82, "What works today", "Interactive geographic context, county search, cross-filtering and several complementary chart types.", "CAPABILITY", GREEN, 11)
    card(slide, 4.78, 2.72, 3.76, 2.82, "What remains illustrative", "Poverty, revenue, budgets and the absorption proxy are synthetic. The remote CSV cites the 2019 census; the fallback's provenance is not separately documented.", "DATA QUALITY", ORANGE, 11)
    card(slide, 8.81, 2.72, 3.76, 2.82, "Next steps", "Use official, dated county data; document units and definitions; validate calculations; then revisit the policy questions.", "ROADMAP", GREEN, 11)
    slide.text(0.78, 5.95, 11.5, 0.58, "Until verified data replace the demo fields, use the dashboard to learn the interface and visualization techniques—not to make policy or budget decisions.", 13, INK, True)
    footer(slide, 11)
    return slide


def main():
    slides = [
        slide_one(),
        slide_two(),
        slide_three(),
        slide_four(),
        slide_five(),
        slide_six(),
        slide_seven(),
        slide_eight(),
        slide_nine(),
        slide_ten(),
        slide_eleven(),
    ]
    with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
        for name, content in package_parts(slides).items():
            archive.writestr(name, content)
    print(f"Created {OUTPUT} ({len(slides)} slides)")


if __name__ == "__main__":
    main()
