# import requests
# import json
# import pandas as pd
# import datetime
# from dateutil.parser import parse

# # from apiSecrets import apiKey
# # from LoggingFramework import Utility, Config

# url = "https://api-fxpractice.oanda.com/v3"
# accUrl = f"{url}/accounts"
# # oandaTocken = "Bearer a680af6899b8aa9b46d8fbfaa247aa32-972acce1bf20cfa0b87e9f721b7ae1fc"
# oandaTocken = "Bearer 3f33c031b2ec6cd2d0ddd3148a5584a0-dd272b6d22a0f6145006247b47f4a536"


# header = {
#     "Authorization": oandaTocken,
#     "Content-Type": "application/json",
# }

# payload = {}

# accId = requests.get(accUrl, headers=header).json()["accounts"][0]["id"]

# openTradesHeader = {
#     "Authorization": oandaTocken,
#     "accountID": accId,
#     "Accept-Datetime-Format": "RFC3339",
# }

# oPosUrl = f"{accUrl}/{accId}/openTrades"
# openPositions = requests.get(oPosUrl, headers=openTradesHeader)


# # for trade in openPositions.json()["trades"]:
# #     print(json.dumps(trade, indent=2))

# # orderID = 11589
# # tradeUrl = f"{accUrl}/{accId}/trades/{orderID}"
# # trade = requests.get(tradeUrl, headers=openTradesHeader).json()

# # print(json.dumps(trade, indent=2))

# # order = f"{accUrl}/{accId}/orders/{orderID}"
# # trade = requests.get(order, headers=openTradesHeader).json()
# # # print(json.dumps(trade, indent=2))


# order = 14525
# tradesUrl = f"{accUrl}/{accId}/trades/{order}"
# transactionUrl = f"{accUrl}/{accId}/transactions/{order}"
# trade = requests.get(tradesUrl, headers=openTradesHeader).json()

# # print(json.dumps(trade, indent=2))


# # print(parse(trade["openTime"]).replace(tzinfo=None))

# # print(list(map(int, ["123", "2"])))


# # def getOpenTradesDB():
# #     headers = {
# #         "apiKey": apiKey,
# #         # "Content-Type": "json"
# #     }
# #     return requests.get(Config.getTradebookUrl, headers=headers).json()

# # for v in getOpenTradesDB():
# #     print(v)

# """     "closeTime": "2020-12-04T17:10:01.944775572Z",
#     "averageClosePrice": "1833.454" """

# apiKey = "cknr6ttn000761so7ve1vhay0-eJbh11j08cScQDt9lPMGEAYFljES99Dv"
# apiUrl = "api.alphagoldmine.com/api"
# # apiUrl = "http://dev.api.alphagoldmine.com/api"
# # cbstatementsUrl = f"https://{apiUrl}/market/alternative/cbstatements"

# # a = requests.get(cbstatementsUrl,headers={'apiKey':apiKey})
# # data = pd.DataFrame(a.json()["rows"])
# # data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
# # fedStatemtents = list(data["datetime"])

# dates = [
#     "16-Jun-21 10:10:10",
#     # "28-Jul-21",
#     # "22-Sep-21",
#     # "3-Nov-21",
#     # "15-Dec-21",
# ]

# dates = [parse(d) for d in dates]
# # print(dates)

# dt = dates[0]

# import pytz

# print(dt.hour, dt.minute)

# ny = pytz.timezone("America/New_York")
# berlin = pytz.timezone("Europe/Berlin")
# dtAware = ny.localize(dt).astimezone(berlin)
# print(dtAware.hour, dtAware.minute)


# # import imp
# # a, b, c = imp.find_module("AlphaModels")
# # a, b, c = imp.find_module("Algorithm.Python")
# # AlphaModels = imp.load_module("AlphaModels",a,b,c)
# # AlphaModels
# # print(AlphaModels)


# def asd():
#     print("hallo")


# l = [
#     1,
#     2,
#     3,
#     4,
#     5,
# ]


# import os


# dic = {"asd": 2}


# def alpha(dic):
#     print(dic)


# class Dic:
#     def __init__(self, dic) -> None:
#         self.dic = dic

#     def __repr__(self) -> str:
#         return "%s(%r)" % (self.__class__, self.__dict__)


# class other:
#     def __init__(self, dic) -> None:
#         self.dic = dic

#     def __repr__(self) -> str:
#         return "%s(%r)" % (self.__class__, self.__dict__)

import os

f = "test.test"
os.mknod(f)

os.remove(f)
os.remove(f)


def dump(self):
    with open(Config.TRADEBOOK_PATH, "wb") as outp:
        pickle.dump(self.book, outp)


def load(self):
    with open(Config.TRADEBOOK_PATH, "rb") as inp:
        self.book = pickle.load(inp)
