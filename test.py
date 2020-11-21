import requests
import json
import pandas as pd

url = "https://api-fxpractice.oanda.com/v3"
accUrl = f"{url}/accounts"
oandaTocken = "Bearer YOUR_OANDA_ACCESS_TOKEN"


header = {
    "Authorization": oandaTocken,
    'Content-Type': 'application/json',
}

payload = {}

accId = requests.get(accUrl, headers=header).json()["accounts"][0]["id"]

openTradesHeader = {
    "Authorization": oandaTocken,
    "accountID": accId,
    "Accept-Datetime-Format": "RFC3339",
}

oPosUrl = f"{accUrl}/{accId}/openTrades"
openPositions = requests.get(oPosUrl, headers=openTradesHeader)

trades = pd.DataFrame(openPositions.json()["trades"])

for trade in openPositions.json()["trades"]:
    print(json.dumps(trade, indent=2))


print(list(trades))

