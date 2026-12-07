"""Dohvat TikTok videa preko Apify TikTok Scrapera – pretraga videa iz zadnja 24 h."""
import os
import time
import requests

API = "https://api.apify.com/v2"

ACTOR = "clockworks~tiktok-scraper"


def fetch_search(queries, per_query=25, date_filter="PAST_24_HOURS", max_cost=1.0):
    """Pokrene run, čeka do 15 min da završi, vrati sve videe (sync poziv puca nakon 5 min)."""
    token = os.environ["APIFY_TOKEN"]
    r = requests.post(f"{API}/acts/{ACTOR}/runs", params={"token": token, "maxTotalChargeUsd": max_cost},
                      timeout=60,
                      json={"searchQueries": queries, "searchSection": "/video",
                            "videoSearchDateFilter": date_filter, "resultsPerPage": per_query,
                            "shouldDownloadVideos": False, "shouldDownloadCovers": False,
                            "shouldDownloadSlideshowImages": False, "shouldDownloadAvatars": False,
                            "shouldDownloadMusicCovers": False})
    r.raise_for_status()
    run = r.json()["data"]
    deadline = time.time() + 900
    while run["status"] in ("READY", "RUNNING") and time.time() < deadline:
        time.sleep(15)
        run = requests.get(f"{API}/actor-runs/{run['id']}", params={"token": token}, timeout=60).json()["data"]
    print("Apify run:", run["status"])
    # i kad run stane zbog limita troška (ABORTED/TIMED-OUT), vrati ono što je stigao skupiti
    items = requests.get(f"{API}/datasets/{run['defaultDatasetId']}/items", params={"token": token, "clean": "true"},
                         timeout=120)
    items.raise_for_status()
    data = items.json()
    if not data and run["status"] not in ("SUCCEEDED",):
        raise RuntimeError(f"Apify run {run['status']}: {run.get('statusMessage', '')}")
    return data
