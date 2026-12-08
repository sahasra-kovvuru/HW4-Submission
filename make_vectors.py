"""Build HW4 vector tables using only the supplied files and a fixed SIC-like taxonomy.

Run from this directory: python make_vectors.py
Requires numpy. Outputs are deterministic and do not use network access.
"""
from __future__ import annotations

import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DIM = 16

# A transparent rules-based proxy for industry. The ordering is the vector schema.
SECTORS = [
    ("software_cloud", ("software", "cloud", "saas", "autodesk", "servicenow", "workday", "adobe", "salesforce", "figma", "netskope", "liftoff", "navan", "niq global", "mccraw hill", "mcgraw hill", "education", "wealthfront", "pattern group", "exzeo", "verisk", "palantir", "intuit", "synopsys", "appLovin")),
    ("internet_marketplaces_media", ("internet", "platform", "e-commerce", "mercadolibre", "shopify", "booking", "uber", "spotify", "stubhub", "via transportation", "klarna", "paypay", "bally", "black rock coffee", "yesway", "suja", "comcast", "meta", "alphabet", "amazon", "figr", "bullish", "gemini", "bgin", "telecom", "communications", "media", "verizon", "at&t", "gloo", "ctw", "mccraw hill", "mcgraw hill", "niq global")),
    ("semiconductors_hardware", ("semiconductor", "nvidia", "advanced micro", "amd", "broadcom", "analog devices", "lam research", "micron", "intel", "kla corp", "asml", "arista", "ambiq", "cerebras", "quantinuum", "micware", "whitefiber", "white fiber")),
    ("biopharma", ("pharma", "therapeutic", "therapeutics", "biomedical", "biopharma", "biotechnology", "biotech", "pharmaceutical", "lilly", "abbvie", "merck", "pfizer", "amgen", "gilead", "bristol", "zoetis", "evommune", "billiontoone", "nasus", "turn therapeutics", "kailera", "avalyn", "parabilis", "kardigan", "hemab", "odyssey", "minimed", "medline", "l b pharmaceuticals", "lb pharmaceuticals", "optimi health", "seaport therapeutics", "figure technology")),
    ("medical_devices_services", ("medical", "health", "surgical", "imaging", "diagnostic", "heartflow", "shoulder innovations", "carlsmed", "capsoVision", "capso vision", "boston scientific", "medtronic", "johnson & johnson", "intuitive surgical", "becton", "mckesson", "cvs", "park dental", "alamar biosciences", "mobia medical", "lumexa", "odyssey")),
    ("banks_lenders", ("bank", "bancshares", "bancgroup", "financial services", "financial corp", "financial corporation", "citigroup", "jpmorgan", "cincinnati financial", "av idbank", "avidbank", "central bancompany", "coastalsouth", "first carolina", "forbright", "pershing square", "lincoln international")),
    ("capital_markets_asset_managers", ("capital markets", "investment", "asset management", "blackrock", "black rock", "berkshire", "morgan stanley", "goldman", "schwab", "cme group", "s&p global", "msci", "miami international holdings", "miax", "bullish", "gemini space", "figure technology", "wealthfront", "kkr", "blackstone")),
    ("insurance", ("insurance", "chubb", "aon", "accelerant", "neptune insurance", "exzeo", "verisk")),
    ("consumer_retail_apparel", ("retail", "home depot", "walmart", "nike", "mcdonald", "booking", "bally", "coffee", "yesway", "stubhub", "shopify", "mercadolibre", "pattern group", "one & one", "wealthfront")),
    ("food_beverage_household", ("food", "beverage", "coca-cola", "coca cola", "pepsico", "colgate", "suja", "black rock coffee", "laundry", "alliance laundry", "procter", "billiontoone")),
    ("industrials_machinery", ("industrial", "machinery", "caterpillar", "deere", "parker-hannifin", "eaton", "rockwell", "trane", "honeywell", "legence", "arxis", "madison air", "innio", "alliance laundry", "cardinal infrastructure", "waterbridge", "smart logistics", "slgb", "gmr solutions", "texxon", "andersen group", "elmet", "dsc holdings", "dpc holdings", "sinda")),
    ("aerospace_defense", ("aerospace", "aer ospace", "defense", "defence", "firefly aerospace", "beta technologies", "aevex", "hawkeye", "hawkeye 360", "space exploration", "spacex", "swarmer", "applied aerospace", "guardian metal", "gran de", "grande group", "gran")),
    ("energy_utilities", ("energy", "electric", "utility", "utilities", "oil", "gas", "solar", "ge vernova", "nextera", "chevron", "conocophillips", "slb", "constellation energy", "fervo", "waterbridge", "x-energy", "x-energy", "x-energy", "xe")),
    ("materials_mining_chemicals", ("materials", "chemical", "mining", "mineral", "metal", "silver", "rare earth", "copper", "freeport", "linde", "sherwin", "ecolab", "guardian metal", "silver bow", "sunshine silver", "elmet", "ping an biomedical", "coastal south")),
    ("transport_travel_logistics", ("transport", "travel", "airline", "rail", "railroad", "booking", "uber", "csx", "navan", "via transportation", "smart logistics", "micware", "liftoff mobile", "seaport", "eagleRock", "erock")),
    ("real_estate_business_services", ("real estate", "reit", "prologis", "prologis", "commercial", "consulting", "business services", "data", "analytics", "intelligence", "cintas", "aon", "niq", "figure technology", "lincoln international", "eagle rock", "eaglerock", "eagleRock land", "gloo", "texxon")),
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def sector_for(company: dict[str, str]) -> int:
    text = (company["company_name"] + " " + company["ticker"]).lower()
    # First matching rule wins; ordered terms make the procedure reproducible.
    for i, (_, terms) in enumerate(SECTORS):
        if any(term.lower() in text for term in terms):
            return i
    return DIM - 1


def main() -> None:
    companies = read_csv(DATA / "companies.csv")
    managers = read_csv(DATA / "manager_info.csv")
    holdings = read_csv(DATA / "holdings.csv")
    stock_sector = {r["stock_id"]: sector_for(r) for r in companies}

    # Manager profile: share of log-dollar exposure in each taxonomy group
    # at the last supplied report date. This date was public before 2026-03-02.
    exposure: dict[str, np.ndarray] = {r["manager_id"]: np.zeros(DIM) for r in managers}
    latest = "2025-12-31"
    for row in holdings:
        if row["quarter_end"] != latest:
            continue
        value = max(float(row["value_usd"]), 0.0)
        if value:
            exposure[row["manager_id"]][stock_sector[row["stock_id"]]] += math.log1p(value)

    pooled = np.sum(list(exposure.values()), axis=0)
    if not np.any(pooled):
        raise ValueError("No usable December 2025 positions")
    fallback = pooled / np.linalg.norm(pooled)
    manager_vec = {}
    for manager in managers:
        mid = manager["manager_id"]
        v = exposure[mid]
        norm = np.linalg.norm(v)
        manager_vec[mid] = v / norm if norm else fallback.copy()

    header = [f"d{i}" for i in range(1, DIM + 1)]
    with (ROOT / "stocks.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stock_id", *header])
        for company in companies:
            v = np.zeros(DIM)
            v[stock_sector[company["stock_id"]]] = 1.0
            w.writerow([company["stock_id"], *(f"{x:.12g}" for x in v)])
    with (ROOT / "managers.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["manager_id", *header])
        for manager in managers:
            w.writerow([manager["manager_id"], *(f"{x:.12g}" for x in manager_vec[manager["manager_id"]])])

    print(f"Wrote {len(companies)} stock vectors and {len(managers)} manager vectors.")
    print("Taxonomy counts:")
    for i, (name, _) in enumerate(SECTORS):
        print(f"  {name}: {sum(x == i for x in stock_sector.values())}")


if __name__ == "__main__":
    main()
