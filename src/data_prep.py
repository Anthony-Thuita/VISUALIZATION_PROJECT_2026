import re

import pandas as pd
import numpy as np


FALLBACK_DATA = {
    'County': [
        'Nairobi', 'Mombasa', 'Kwale', 'Kilifi', 'Tana River', 'Lamu', 'Taita Taveta', 'Garissa',
        'Wajir', 'Mandera', 'Marsabit', 'Isiolo', 'Meru', 'Tharaka-Nithi', 'Embu', 'Kitui',
        'Machakos', 'Makueni', 'Nyandarua', 'Nyeri', 'Kirinyaga', 'Murang\'a', 'Kiambu', 'Turkana',
        'West Pokot', 'Samburu', 'Trans Nzoia', 'Uasin Gishu', 'Elgeyo-Marakwet', 'Nandi',
        'Baringo', 'Laikipia', 'Nakuru', 'Narok', 'Kajiado', 'Kericho', 'Bomet', 'Kakamega',
        'Vihiga', 'Bungoma', 'Busia', 'Siaya', 'Kisumu', 'Homa Bay', 'Migori', 'Kisii', 'Nyamira'
    ],
    'Population': [
        4397073, 1208333, 866820, 1453787, 315943, 143920, 340671, 841353, 781263, 867457,
        459785, 268002, 1545714, 393177, 608599, 1136187, 1421932, 987653, 638289, 759164,
        610411, 1056640, 2417735, 926976, 621754, 310327, 990341, 1198417, 454480, 889921,
        667952, 518162, 2162202, 1147779, 998879, 887179, 875689, 1867579, 590013, 1675430,
        861515, 993183, 1155574, 1098580, 1116436, 1266860, 605576
    ],
    'Land Area (Sq. Km)': [
        696, 220, 8270, 12610, 3530, 6184, 17000, 45000, 56000, 25900, 66600, 25600, 7010,
        2600, 2820, 30496, 6043, 7997, 3242, 2361, 1468, 2559, 2543, 68233, 9158, 2100, 2495,
        3345, 5690, 2885, 11000, 9700, 7496, 17990, 21990, 2505, 2190, 3033, 531, 2069, 1696,
        2530, 2085, 3235, 2475, 2199, 897
    ],
    'Population Density (No. per Sq. Km)': [
        6318, 5492, 105, 115, 89, 23, 20, 19, 14, 33, 7, 10, 221, 151, 216, 37, 235, 124,
        197, 321, 416, 413, 951, 14, 68, 148, 397, 348, 80, 308, 61, 53, 288, 64, 45, 354,
        400, 616, 1111, 810, 509, 392, 554, 340, 451, 576, 676
    ]
}


def _find_column(columns, *candidates):
    normalized = {re.sub(r'[^a-z0-9]+', '', str(col).lower()): col for col in columns}
    for candidate in candidates:
        key = re.sub(r'[^a-z0-9]+', '', str(candidate).lower())
        if key in normalized:
            return normalized[key]
    return None


def _normalize_dataframe(df):
    df = df.copy()
    df.columns = [str(col).strip() for col in df.columns]

    county_col = _find_column(df.columns, 'County', 'county', 'name', 'County Name', 'countyname')
    if county_col is not None and county_col != 'County':
        df = df.rename(columns={county_col: 'County'})

    population_col = _find_column(df.columns, 'Population', 'population', 'Total Population')
    if population_col is not None and population_col != 'Population':
        df = df.rename(columns={population_col: 'Population'})

    land_col = _find_column(df.columns, 'Land Area (Sq. Km)', 'Land Area', 'Area Sq Km', 'Area (Sq. Km)')
    if land_col is not None and land_col != 'Land Area (Sq. Km)':
        df = df.rename(columns={land_col: 'Land Area (Sq. Km)'})

    density_col = _find_column(
        df.columns,
        'Population Density (No. per Sq. Km)',
        'Population Density',
        'Density (No. per Sq. Km)',
        'Population density'
    )
    if density_col is not None and density_col != 'Population Density (No. per Sq. Km)':
        df = df.rename(columns={density_col: 'Population Density (No. per Sq. Km)'})

    if 'County' not in df.columns and len(df.columns):
        df = df.rename(columns={df.columns[0]: 'County'})

    if 'Population' not in df.columns:
        return df

    for column in ['Population', 'Land Area (Sq. Km)', 'Population Density (No. per Sq. Km)']:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column].astype(str).str.replace(',', '', regex=False),
                errors='coerce'
            )

    return df


def _build_features(df):
    df = df.copy()
    df = df.dropna(subset=['County']).copy()
    df['County'] = df['County'].astype(str).str.replace(r'\s+', ' ', regex=True).str.strip()

    for column in ['Population', 'Land Area (Sq. Km)', 'Population Density (No. per Sq. Km)']:
        if column in df.columns:
            df[column] = pd.to_numeric(df[column], errors='coerce')

    numeric_columns = [column for column in ['Population', 'Land Area (Sq. Km)', 'Population Density (No. per Sq. Km)'] if column in df.columns]
    if numeric_columns:
        medians = df[numeric_columns].median()
        df[numeric_columns] = df[numeric_columns].fillna(medians).fillna(0.0)

    density_column = 'Population Density (No. per Sq. Km)'
    if density_column not in df.columns:
        if 'Population' in df.columns and 'Land Area (Sq. Km)' in df.columns:
            land_area = df['Land Area (Sq. Km)'].replace(0, np.nan)
            df[density_column] = (df['Population'] / land_area).fillna(0.0)
        else:
            df[density_column] = 0.0
    else:
        df[density_column] = pd.to_numeric(df[density_column], errors='coerce')
        if 'Population' in df.columns and 'Land Area (Sq. Km)' in df.columns:
            land_area = df['Land Area (Sq. Km)'].replace(0, np.nan)
            calculated_density = df['Population'] / land_area
            df[density_column] = df[density_column].fillna(calculated_density)
        df[density_column] = df[density_column].fillna(0.0)

    rng = np.random.default_rng(42)
    n = len(df)
    df['OwnSourceRevenue'] = df['Population'] * rng.uniform(0.001, 0.005, size=n)
    df['BudgetAllocation'] = df['Population'] * rng.uniform(0.003, 0.012, size=n)
    df['PovertyRate'] = rng.uniform(20.0, 75.0, size=n)

    population = df['Population'].to_numpy(dtype=float)
    df['PerCapitaRevenue'] = np.divide(
        df['OwnSourceRevenue'].to_numpy(dtype=float) * 1_000_000,
        population,
        out=np.zeros(n, dtype=float),
        where=np.isfinite(population) & (population != 0),
    )
    budget_allocation = df['BudgetAllocation'].replace(0, np.nan)
    df['BudgetAbsorptionEfficiency'] = np.where(
        budget_allocation.notna(),
        (df['OwnSourceRevenue'] / budget_allocation) * 100,
        0.0
    )

    df['PovertyCategory'] = pd.cut(
        df['PovertyRate'],
        bins=[0, 30, 50, 100],
        labels=['Low Poverty', 'Moderate Poverty', 'High Poverty']
    )

    return df


def load_and_prep_data():
    """Load Kenya county data and generate the derived dashboard metrics."""
    url = "https://raw.githubusercontent.com/GichanaMayaka/Kenya-Dataset/main/kenya-population-land-area-population-density_by_county.csv"

    try:
        df = pd.read_csv(url, dtype=str)
        df = _normalize_dataframe(df)
        if 'County' in df.columns and 'Population' in df.columns:
            return _build_features(df)
    except Exception:
        pass

    fallback = pd.DataFrame(FALLBACK_DATA)
    return _build_features(_normalize_dataframe(fallback))