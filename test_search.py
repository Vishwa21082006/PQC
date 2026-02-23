# NOTE: The import might now be 'duckduckgo_search' OR 'ddgs' depending on the version.
# The new standard is usually just:
from duckduckgo_search import DDGS

import json

print("Testing DuckDuckGo Search...")
try:
    # We explicitly ask for US English results
    results = DDGS().text("Current Price of Bitcoin", region='us-en', max_results=3)
    
    if results:
        print("✅ Success! Found results:")
        print(json.dumps(results, indent=2))
    else:
        print("⚠️ Connected, but no results found. (Try removing region='us-en')")

except Exception as e:
    print(f"❌ Error: {e}")