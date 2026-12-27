import sys
from pathlib import Path
from typing import Any, Literal, TypedDict

import matplotlib.pyplot as plt

from helpers import api_rc, is_valid_int, try_get

BASE_URL = "https://api.restcountries.com/countries/v5"
FIELDS = "names.common,capitals,region,population,area"
LIMIT: int = 100
"""Max return amount per api request on the free plan"""


# region part-1
class CountrySummary(TypedDict):
    name: str
    capital: str
    region: str
    population: int
    area_k2: float


class QueryParams(TypedDict):
    response_fields: str
    offset: int
    limit: int


def main():
    api_key: str = api_rc()  # test for api key in env variable
    raw: list[dict[str, Any]] = fetch_countries(
        api_key=api_key
    )  # try_get countries return list of dicts
    countries: list[CountrySummary] = parse_countries(raw_countries=raw)  # Process
    print(f"Loaded {len(countries)} countries.")
    # if countries:
    #     print(countries[0])
    try:
        while True:
            choice: int = menu()
            if choice == 1:
                search_by_name(countries=countries)
            elif choice == 2:
                filter_by_region(countries=countries)
            elif choice == 3:
                _ = top_ten(countries=countries)
            elif choice == 4:
                result: (
                    tuple[list[CountrySummary], Literal["population", "area_k2"]] | None
                ) = top_ten(countries=countries, plot=True)
                if result is not None:
                    top, key = result
                    saved = plot_top_ten(top=top, key=key)  # pyright: ignore[reportArgumentType]
                    print(f"Chart saved to {saved}")
            elif choice == 5:
                print("Goodbye!")
                break
    except KeyboardInterrupt:  # catches ctrl+c
        print("\nGoodbye!")


def fetch_countries(
    api_key: str, fields: str = FIELDS, limit: int = LIMIT
) -> list[dict[str, Any]]:
    headers: dict[str, str] = {"Authorization": f"Bearer {api_key}"}
    offset: int = 0
    url = BASE_URL
    params: QueryParams = {
        "response_fields": fields,
        "offset": offset,  # offset=0 (countries 1–100) offset=100 (countries 101–200) offset=200 (countries 201–249)
        "limit": limit,  # Max of 100 of the 250 needed.
    }
    raw_countries: list[dict[str, Any]] = []
    more = True

    while more:
        # request the URL above, adding offset to the query string
        # add this page's ["data"]["objects"] to all_countries
        # read ["data"]["meta"]["more"], and add 100 to offset
        response = try_get(url=url, params=params, headers=headers)
        if response is None:
            sys.exit(1)  # raises HTTPError for 4xx or 5xx
        data = response.json()
        raw_countries.extend(data["data"]["objects"])  # countries is a list of dicts
        more = data["data"]["meta"]["more"]
        params["offset"] += limit
    return raw_countries


def parse_countries(raw_countries: list[dict[str, Any]]) -> list[CountrySummary]:
    summary: list[CountrySummary] = []
    for raw in raw_countries:
        capitals = raw.get("capitals") or []
        summary.append(
            CountrySummary(
                name=(raw.get("names") or {}).get("common", "Unknown"),
                capital=capitals[0].get("name", "N/A") if capitals else "N/A",
                region=raw.get("region", "Unknown"),
                population=raw.get("population", 0),
                area_k2=(raw.get("area") or {}).get("kilometers", 0),
            )
        )

    return summary


def format_country(c: CountrySummary) -> str:
    return (
        f"{c['name']} | Capital: {c['capital']} | Region: {c['region']} "
        f"| Pop: {c['population']:,} | Area: {c['area_k2']:,.0f} km^2"
    )


def menu() -> int:
    print(
        "\n=== Country Explorer ===\n"
        "1. Search by name\n"
        "2. Filter by region\n"
        "3. Top 10 by population or area\n"
        "4. Charted\n"
        "5. Quit"
    )
    while True:
        choice: int = is_valid_int(ghosttext="Choose an option (1-5): ")
        if 1 <= choice <= 5:
            return choice
        print("Please enter a number from 1 to 5.")


def search_by_name(countries: list[CountrySummary]) -> None:
    query: str = input("Enter country name: ").strip().lower()
    if not query:
        print("Search term cannot be empty.")
        return
    matches: list[CountrySummary] = [c for c in countries if query in c["name"].lower()]
    if not matches:
        print(f"No countries found matching '{query}'.")
        return
    for c in matches:
        print(format_country(c))


def filter_by_region(countries: list[CountrySummary]) -> None:
    region: str = input("Enter region (e.g. Europe): ").strip().lower()
    matches: list[CountrySummary] = [
        c for c in countries if c["region"].lower() == region
    ]
    matches.sort(key=lambda c: c["population"], reverse=True)
    if not matches:
        print(f"No countries found in '{region}'.")
        return
    for c in matches:
        print(format_country(c))


def top_ten(
    countries: list[CountrySummary], plot: bool = False
) -> tuple[list[CountrySummary], Literal["population", "area_k2"]] | None:
    choice: str = input("Sort by (population / area): ").strip().lower()
    if choice == "population":
        key = "population"
    elif choice == "area":
        key = "area_k2"
    else:
        print("Please enter 'population' or 'area'.")
        return

    top: list[CountrySummary] = sorted(countries, key=lambda c: c[key], reverse=True)[
        :10
    ]
    # Have to think backwards or maybe sideways?
    if plot:
        return (top, key)  # pyright: ignore[reportReturnType]
    else:
        for index, value in enumerate(top, start=1):
            print(f"{index}. {format_country(c=value)}")


# endregion part-1


# region part-2
def plot_top_ten(
    top: list[CountrySummary], key: Literal["population", "area_k2"]
) -> Path:
    output_path = Path(__file__).parent / f"top_10_{key}.png"
    label = "Population" if key == "population" else "Area (km²)"

    names = [c["name"] for c in top]
    values = [c[key] for c in top]

    plt.figure(figsize=(10, 6))
    plt.barh(y=names, width=values)
    plt.xlabel(label)
    plt.ylabel("Country")
    plt.title(f"Top 10 Countries by {label}")
    plt.ticklabel_format(style="plain", axis="x")
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(fname=output_path, bbox_inches="tight")
    plt.show()
    plt.close()
    return output_path


# endregion part-2
# endregion assignment

if __name__ == "__main__":
    main()
