# Country Explorer CLI

A command-line tool that pulls live country data from the REST Countries API so you can search by name, filter by region, rank the top 10 by population or area, and save horizontal bar charts as PNGs.

Extension track: Option A (Visualization).

## API

This project uses [REST Countries v5](https://restcountries.com/docs/countries) (`https://api.restcountries.com/countries/v5`).

Requests are paginated at `limit=100`, advancing `offset` until `data.meta.more` is `False`, with `response_fields=names.common,capitals,region,population,area` and an `Authorization: Bearer <API_KEY>` header.

## Installation

1. Clone this repository:

   ```powershell
   git clone https://github.com/dsire0/python-intro-final-project.git
   cd python-intro-final-project
   ```

2. Create a virtual environment and install dependencies:

   With `uv` (uses `pyproject.toml` and `uv.lock`):

   ```powershell
   uv sync
   ```

   Or with standard `venv` and `pip`: 
   
   pip alone is dangerous / destroys dependency trees / wipes wheels. always --dry-run when possible. Dependency chains can be brutal.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1    # PowerShell (macOS/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```

3. Set your API key as an environment variable (never commit it):

   ```powershell
   # PowerShell
   $env:RESTCOUNTRIES_API_KEY = "your_api_key_here"
   ```

   ```bash
   # macOS / Linux
   export RESTCOUNTRIES_API_KEY="your_api_key_here"
   ```

## Usage

```powershell
uv run python main.py
# or, with .venv activated:
python main.py
```

The script fetches all countries over three requests at startup and serves every lookup from memory through a menu loop.

## CLI interactions

1. Search by name: case-insensitive partial match against country names (for example, `land` matches Finland, Iceland, and Ireland).
2. Filter by region: prints every country in the chosen region (such as `Europe`, `Asia`, or `Americas`), sorted from highest to lowest population.
3. Top 10 by population or area: asks for `population` or `area` and prints a numbered 1–10 list.
4. Charted: asks for `population` or `area`, plots the top 10 as a horizontal bar chart with `matplotlib`, and saves the PNG next to `main.py` using `pathlib`.
5. Quit: exits the loop (`Ctrl+C` is caught cleanly too).

Non-integer menu entries, out-of-range numbers, empty searches, unknown regions, and API or network failures print an error message instead of a traceback.

## Visualization

![Top 10 Countries by Population](top_10_population.png)

![Top 10 Countries by Area (km²)](top_10_area_k2.png)

Both charts rank the top 10 countries from the live REST Countries v5 dataset, one by population and one by land area in square kilometers.

Both metrics skew hard at the top. India and China sit near 1.4 billion people, roughly four times the United States in third place (~340 million). On the area chart, Russia (~17 million km²) and Antarctica (~14 million km²) sit well ahead of Canada in third (~10 million km²). Only 5 countries appear on both top-10 lists (India, China, United States, Brazil, and Russia). Antarctica is #2 in land area despite having almost no permanent population.

I used horizontal bar charts (`plt.barh`) instead of vertical bars so country names like "United States" and "Kazakhstan" sit flat on the y-axis without rotating or clipping. Inverting the y-axis puts #1 at the top so the ranking reads top to bottom.

## Video Demo

[Country Explorer CLI — Video Demo](https://drive.google.com/file/d/1ODTTpD0BQSW24JOiOoWDQrB5y8eqaEJn/view?usp=sharing)
