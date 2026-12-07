"""Dohvat TikTok videa po hashtagovima preko Apify TikTok Hashtag Scrapera."""
import os
import requests

ACTOR = "clockworks~tiktok-hashtag-scraper"


def fetch_hashtags(hashtags, per_hashtag=100, max_cost=1.0):
    token = os.environ["APIFY_TOKEN"]
    url = f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
    r = requests.post(url, params={"token": token, "maxTotalChargeUsd": max_cost}, timeout=600,
                      json={"hashtags": hashtags, "resultsPerPage": per_hashtag,
                            "shouldDownloadVideos": False, "shouldDownloadCovers": False})
    r.raise_for_status()
    return r.json()
