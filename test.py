import requests
import json
import pandas as pd
import datetime
from dateutil.parser import parse

url = "https://api-fxpractice.oanda.com/v3"
accUrl = f"{url}/accounts"
oandaTocken = "Bearer a680af6899b8aa9b46d8fbfaa247aa32-972acce1bf20cfa0b87e9f721b7ae1fc"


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

# for trade in openPositions.json()["trades"]:
#     print(json.dumps(trade, indent=2))



tradesUrl = f"{accUrl}/{accId}/transactions/4590"
trade = requests.get(tradesUrl, headers=openTradesHeader).json()#["trade"]

print(json.dumps(trade, indent=2))


# print(parse(trade["openTime"]).replace(tzinfo=None))
