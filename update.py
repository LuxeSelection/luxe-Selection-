# update.py
# Wird gestartet von: .github/workflows/github_workflows_update.yml
import os, json, datetime
stand = datetime.datetime.now().strftime("%d.%m.%Y, %H:%M Uhr")
if not os.getenv("PAAPI_ACCESS_KEY"):
    print("Keine PA-API-Keys: Produkte bleiben unveraendert. Kein Scraping.")
    print("Keys: partnernet.amazon.de -> Tools -> Product Advertising API")
    raise SystemExit(0)
with open("produkte.json","w",encoding="utf-8") as f:
    json.dump({"stand":stand,"produkte":[]},f,ensure_ascii=False,indent=2)
print("Aktualisiert",stand)