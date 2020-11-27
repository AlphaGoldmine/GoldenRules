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

orderID = 6627
tradeUrl = f"{accUrl}/{accId}/trades/{orderID}"
trade = requests.get(tradeUrl, headers=openTradesHeader).json()

# print(json.dumps(trade, indent=2))

order = f"{accUrl}/{accId}/orders/{orderID}"
trade = requests.get(order, headers=openTradesHeader).json()
print(json.dumps(trade, indent=2))


order = 7069
tradesUrl = f"{accUrl}/{accId}/trades/{order}"
transactionUrl = f"{accUrl}/{accId}/transactions/{order}"

# trade = requests.get(tradesUrl, headers=openTradesHeader)#.json()#["trade"]
# if trade.status_code == 404:
tradeIds = []
transaction = requests.get(transactionUrl, headers=openTradesHeader).json()["transaction"]
# print(json.dumps(transaction, indent=2))
if "tradeOpened" in transaction:
    tradeIds.append(transaction["tradeOpened"]["tradeID"])
if "tradeReduced" in transaction:
    tradeIds.append(transaction["tradeReduced"]["tradeID"])
if "tradesClosed" in transaction:
    # print(json.dumps(transaction["tradesClosed"], indent=2))
    for trade in transaction["tradesClosed"]:
        tradeIds.append(trade["tradeID"])
print(tradeIds)
trades = []
for tradeId in tradeIds:
    trades.append(requests.get(f"{accUrl}/{accId}/trades/{tradeId}", headers=openTradesHeader).json()["trade"])

# print(json.dumps(trades, indent=2))


# print(parse(trade["openTime"]).replace(tzinfo=None))

# print(list(map(int, ["123", "2"])))