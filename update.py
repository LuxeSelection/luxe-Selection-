import os, json, base64, urllib.request, urllib.parse
from datetime import date

KATEGORIEN = {
    "Technik": "Bluetooth Kopfhörer",
    "Küche": "Airfryer",
    "Zuhause": "LED Lampe",
    "Gaming": "Gaming Headset",
    "Sport": "Fitness Tracker",
}

def lade_json(name):
    try:
        with open(name, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"stand": "", "produkte": []}

def speichere_json(name, daten):
    with open(name, "w", encoding="utf-8") as f:
        json.dump(daten, f, ensure_ascii=False, indent=2)

def ebay_token(client_id, client_secret):
    daten = urllib.parse.urlencode({
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope"
    }).encode()
    auth = base64.b64encode(f"{client_id}:{client_secret}".encode()).decode()
    req = urllib.request.Request(
        "https://api.ebay.com/identity/v1/oauth2/token",
        data=daten,
        headers={"Authorization": f"Basic {auth}",
                 "Content-Type": "application/x-www-form-urlencoded"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]

def ebay_suche(token, suchwort, campaign_id):
    q = urllib.parse.urlencode({"q": suchwort, "limit": "6",
                                "filter": "buyingOptions:{FIXED_PRICE},itemLocationCountry:DE"})
    req = urllib.request.Request(
        f"https://api.ebay.com/buy/browse/v1/item_summary/search?{q}",
        headers={"Authorization": f"Bearer {token}",
                 "X-EBAY-C-MARKETPLACE-ID": "EBAY_DE",
                 "X-EBAY-C-ENDUSERCTX": f"affiliateCampaignId={campaign_id}"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r).get("itemSummaries", [])

def main():
    heute = date.today().strftime("%d.%m.%Y")

    # Amazon: ohne PA-API nichts kaputt machen, nur Stand setzen
    amazon = lade_json("produkte.json")
    if amazon.get("produkte"):
        amazon["stand"] = heute
        speichere_json("produkte.json", amazon)
        print(f"Amazon: {len(amazon['produkte'])} Produkte behalten.")
    else:
        print("Amazon: keine Produkte, Datei bleibt unveraendert.")

    # eBay: vollautomatisch mit Bild, Preis und Link
    client_id = os.getenv("EBAY_CLIENT_ID")
    client_secret = os.getenv("EBAY_CLIENT_SECRET")
    campaign_id = os.getenv("EBAY_CAMPAIGN_ID", "")

    if not client_id or not client_secret:
        print("Keine eBay-API-Keys: ebay.json bleibt unveraendert.")
        return

    token = ebay_token(client_id, client_secret)
    produkte = []
    for kategorie, suchwort in KATEGORIEN.items():
        for item in ebay_suche(token, suchwort, campaign_id):
            preis = item.get("price", {})
            produkte.append({
                "kategorie": kategorie,
                "emoji": "🛍️",
                "name": item.get("title", "")[:90],
                "beschreibung": "",
                "specs": item.get("condition", "Siehe Angebot"),
                "sterne": 4.5,
                "preis": f"{preis.get('value','')} {preis.get('currency','EUR')}".strip(),
                "bild": item.get("image", {}).get("imageUrl", ""),
                "link": item.get("itemAffiliateWebUrl") or item.get("itemWebUrl", "")
            })

    if produkte:
        speichere_json("ebay.json", {"stand": heute, "produkte": produkte})
        print(f"eBay: {len(produkte)} Produkte gespeichert.")
    else:
        print("eBay: nichts gefunden, alte ebay.json bleibt.")

if __name__ == "__main__":
    main()
