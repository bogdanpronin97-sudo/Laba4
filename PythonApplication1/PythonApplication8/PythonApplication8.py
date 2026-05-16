import pandas as pd
import requests


CSV_URL = "https://raw.githubusercontent.com/mledoze/countries/master/dist/countries.csv"
POP_URL = "https://restcountries.com/v3.1/all?fields=cca3,population"
OUTPUT_EXCEL = "countries_output.xlsx"


def safe_split(value, sep=","):
    if pd.isna(value):
        return []
    return [x.strip() for x in str(value).split(sep) if x.strip()]


def parse_latlng(value, index):
    parts = safe_split(value)
    try:
        return float(parts[index]) if len(parts) > index else None
    except (ValueError, TypeError):
        return None


def get_lat(value):
    return parse_latlng(value, 0)


def get_lng(value):
    return parse_latlng(value, 1)


def get_first_capital(value):
    items = safe_split(value)
    return items[0] if items else ""


def load_population_map():
    try:
        response = requests.get(POP_URL, timeout=30)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as e:
        print(f"Ошибка загрузки населения: {e}")
        return {}

    return {item.get("cca3"): item.get("population") for item in data if item.get("cca3")}


def print_block(title, df):
    print(f"\n{title}")
    print(df.to_string(index=False))


def main():
    df = pd.read_csv(CSV_URL)

    population_map = load_population_map()
    df["population"] = df["cca3"].map(population_map)

    df["capital_main"] = df["capital"].apply(get_first_capital)
    df["latitude"] = df["latlng"].apply(get_lat)
    df["longitude"] = df["latlng"].apply(get_lng)

    # 1. По территории
    print_block(
        "1. 10 самых маленьких стран по территории:",
        df.nsmallest(10, "area")[["name.common", "area"]]
    )

    print_block(
        "1. 10 самых больших стран по территории:",
        df.nlargest(10, "area")[["name.common", "area"]]
    )

    # 2. По населению
    df_population = df.dropna(subset=["population"])

    print_block(
        "2. 10 самых маленьких стран по населению:",
        df_population.nsmallest(10, "population")[["name.common", "population"]]
    )

    print_block(
        "2. 10 самых больших стран по населению:",
        df_population.nlargest(10, "population")[["name.common", "population"]]
    )

    # 3. Франкоязычные
    french_speaking = df[df["languages"].fillna("").str.contains("French", case=False, na=False)]
    print_block(
        "3. Франкоязычные страны:",
        french_speaking[["name.common", "languages"]]
    )

    # 4. Островные
    island_states = df[(df["borders"].isna()) & (df["landlocked"] == 0)]
    print_block(
        "4. Островные государства:",
        island_states[["name.common", "region", "subregion"]]
    )

    # 5. Южное полушарие
    southern = df[df["latitude"] < 0]
    print_block(
        "5. Страны южного полушария:",
        southern[["name.common", "latitude"]]
    )

    # Группировка по букве
    df["first_letter"] = df["name.common"].astype(str).str[0].str.upper()
    grouped_by_letter = df.groupby("first_letter").size().reset_index(name="count")

    print_block(
        "Группировка по первой букве:",
        grouped_by_letter
    )

    # Группы населения
    population_bins = [0, 1_000_000, 10_000_000, 50_000_000, 100_000_000, float("inf")]
    population_labels = ["до 1 млн", "1-10 млн", "10-50 млн", "50-100 млн", "свыше 100 млн"]

    df_population["population_group"] = pd.cut(
        df_population["population"],
        bins=population_bins,
        labels=population_labels,
        include_lowest=True
    )

    print_block(
        "Группировка по населению:",
        df_population.groupby("population_group").size().reset_index(name="count")
    )

    # Группы территории
    area_bins = [0, 1_000, 10_000, 100_000, 1_000_000, float("inf")]
    area_labels = ["до 1 тыс.", "1-10 тыс.", "10-100 тыс.", "100 тыс.-1 млн", "свыше 1 млн"]

    df["area_group"] = pd.cut(
        df["area"],
        bins=area_bins,
        labels=area_labels,
        include_lowest=True
    )
    print_block(
        "Группировка по территории:",
        df.groupby("area_group").size().reset_index(name="count")
    )

    # Excel экспорт
    export_df = df[[
        "name.common",
        "capital_main",
        "population",
        "area",
        "currencies",
        "latitude",
        "longitude"
    ]].copy()

    export_df.columns = [
        "Название",
        "Столица",
        "Население",
        "Территория",
        "Валюта",
        "Широта",
        "Долгота"
    ]

    export_df.to_excel(OUTPUT_EXCEL, index=False)

    print(f"\nФайл Excel сохранён: {OUTPUT_EXCEL}")


if __name__ == "__main__":
    main()
