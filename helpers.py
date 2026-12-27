import os
import sys
from collections.abc import Mapping
from typing import Any

import requests


def is_valid_int(ghosttext: str = "Enter an integer: ") -> int:
    """Loop until the user enters a valid integer and return it."""
    while True:
        raw_input: str = input(f"{ghosttext}")
        try:
            return int(raw_input)
        except ValueError:
            print(f"{raw_input} is not an integer. Try again.")


def try_get(
    url: str | bytes,
    params: Mapping[str, Any] | None = None,
    headers: dict[str, str] | None = None,
    timeout: float = 10.0,
) -> requests.Response | None:
    """Wrap requests.get() in try/except and return the response or None on error."""
    try:
        response = requests.get(
            url=url, params=params, headers=headers, timeout=timeout
        )
        response.raise_for_status()  # raises HTTPError for 4xx or 5xx
        return response
    except requests.exceptions.RequestException as e:
        print(f"HTTP error when trying to connect to {url}.\nError:\n{e}")
        return None


def api_rc() -> str:
    """Read RESTCOUNTRIES_API_KEY from the environment or exit if missing."""
    api_key = os.environ.get("RESTCOUNTRIES_API_KEY")

    if not api_key:
        print("No API key found. Set RESTCOUNTRIES_API_KEY and try again.")
        sys.exit(1)

    print("API key found.")
    return api_key
