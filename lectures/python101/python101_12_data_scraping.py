"""Download the data of chapter XII, and save it into the data folder.

- data/currency_rates.xlsx: the daily reference rates of the European Central
  Bank (ECB) for the euro, in US dollars (EUR/USD) and in British pounds
  (EUR/GBP), from November 2015 on. The ECB sets them every working day at
  14:15 (Central European Time). The file has two sheets: "data" with the
  rates, and "stats" with their average, minimum and maximum.

Run it from the command line, in this folder:

    python python101_12_data_scraping.py

It overwrites the file with the latest data. The exercises of chapter XII
(and the asserts in its solutions) were written for the data until
27 November 2026, so check them after a new download.
"""

import io
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).parent / "data"

ECB_API = "https://data-api.ecb.europa.eu/service/data/EXR/"
START = "2015-11-01"


def download_ecb_rate(currency):
    """Download the ECB's daily reference rate of the euro in another currency.

    Arguments:
        currency: the three-letter code of the other currency, for example "USD".

    Returns:
        The rates, as a pandas Series with the dates as its index.
    """
    # D = daily, SP00 = the reference rate, A = its average (the only one there is)
    address = ECB_API + "D." + currency + ".EUR.SP00.A"
    response = requests.get(address, params={"startPeriod": START, "format": "csvdata"}, timeout=60)
    response.raise_for_status()

    table = pd.read_csv(io.StringIO(response.text), parse_dates=["TIME_PERIOD"])
    return table.set_index("TIME_PERIOD")["OBS_VALUE"]


def download_currency_rates(path):
    """Download the EUR/USD and EUR/GBP rates and save them into an Excel file.

    Arguments:
        path: where to save the xlsx file.

    Returns:
        The number of days saved.
    """
    rates = pd.DataFrame({
        "EUR/USD": download_ecb_rate("USD"),
        "EUR/GBP": download_ecb_rate("GBP"),
    })
    # keep the days that have both rates, oldest first
    rates = rates.dropna().sort_index()
    rates.index.name = "Date"

    stats = pd.DataFrame({
        "Average": rates.mean(),
        "Minimum": rates.min(),
        "Maximum": rates.max(),
    }).transpose().round(3)
    stats.index.name = "Results"

    with pd.ExcelWriter(path) as writer:
        rates.to_excel(writer, sheet_name="data")
        stats.to_excel(writer, sheet_name="stats")

    return len(rates)


# this part only runs when the file is started as a script, not when it is imported
if __name__ == "__main__":
    print("currency_rates.xlsx:", download_currency_rates(DATA / "currency_rates.xlsx"), "days")
