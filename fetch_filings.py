"""Fetch a small SEC 10-K corpus (plain text) into data/.
Public EDGAR data; SEC requires a User-Agent with a contact email."""
import os
import re
import time

import httpx
from bs4 import BeautifulSoup

CAP = 40000  # chars per filing — keeps the graph build small and cheap
COMPANIES = {"hershey": "0000047111", "mondelez": "0001103982"}


def load_env(path=".env"):
    if os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def headers():
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        raise RuntimeError(
            "Set SEC_USER_AGENT in .env to 'Your Name your@email' "
            "(SEC requires a contact in the User-Agent).")
    return {"User-Agent": ua}


def latest_10k(cik):
    url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    r = httpx.get(url, headers=headers(), timeout=30)
    r.raise_for_status()
    f = r.json()["filings"]["recent"]
    for i, form in enumerate(f["form"]):
        if form == "10-K":
            return f["accessionNumber"][i], f["primaryDocument"][i]
    raise RuntimeError("no 10-K found")


def fetch_text(cik, accession, doc):
    acc = accession.replace("-", "")
    url = (f"https://www.sec.gov/Archives/edgar/data/"
           f"{int(cik)}/{acc}/{doc}")
    r = httpx.get(url, headers=headers(), timeout=60)
    r.raise_for_status()
    text = BeautifulSoup(r.text, "html.parser").get_text(" ")
    return re.sub(r"\s+", " ", text).strip()


def main():
    load_env()
    os.makedirs("data", exist_ok=True)
    for name, cik in COMPANIES.items():
        acc, doc = latest_10k(cik)
        text = fetch_text(cik, acc, doc)[:CAP]
        open(f"data/{name}.txt", "w").write(text)
        print(f"{name}: {len(text)} chars -> data/{name}.txt")
        time.sleep(0.5)  # be polite to SEC


if __name__ == "__main__":
    main()
