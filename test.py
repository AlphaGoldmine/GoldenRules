# import requests
# import json
# import pandas as pd
# import datetime
# from dateutil.parser import parse

# # from apiSecrets import apiKey
# # from LoggingFramework import Config, Config

# url = "https://api-fxpractice.oanda.com/v3"
# accUrl = f"{url}/accounts"
# # oandaTocken = "Bearer YOUR_OANDA_ACCESS_TOKEN"
# oandaTocken = "Bearer YOUR_OANDA_ACCESS_TOKEN"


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

# apiKey = "YOUR_ALPHAGOLDMINE_API_KEY"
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

# import numpy as np

# x = 10000
# beta = np.zeros((x, 1))
# for i in range(x):
#     r = np.random.rand()
#     beta[i] = 1 - 10 ** (-r - 1)

#     # beta[i] = r * 0.09 + 0.9
# import matplotlib.pyplot as plt

# plt.hist(beta)
# plt.show()


# grid_h = 10
# grid_w = 12

# Now, we can define a frame of reference. Let positive x be towards the direction down and
# positive y be towards the direction right (following the row-major NumPy convention.)
# Then, keeping with the usual convention that arrays are 0-indexed, max x is then grid_h - 1
# and max y is then grid_w - 1. So, we have:
# Starting location of agent is the bottom-left corner, (max x, min y).
# start_loc = (grid_h - 1, 0)
# # Goal location is the bottom-right corner. (max x, max y).
# goal_loc = (grid_h - 1, grid_w - 1)

# The cliff will contain all the cells between the start_loc and goal_loc.
# cliff = [(grid_h - 1, i) for i in range(1, (grid_w - 1))]

# print(cliff)


import pandas as pd

performanceMatrix = {
    # 2000:[0,0,0,0,0,0,0,0,0,0,0,0],
    # 2001:[0,0,0,0,0,0,0,0,0,0,0,0],
    # 2002:[0,0,0,0,0.8,-1.7,1.7,1.3,-0.3,-0.1,-0.6,6.4],
    2003: [-3.6, -0.9, -0.5, 2.1, -0.6, 2, -0.2, 5.2, 1.8, 2.3, 2, 3.6],
    2004: [-3.3, -0.7, 3.5, 0, 4.6, -0.1, -1.1, -1.5, -0.4, -0.1, -0.7, 11.3],
    2005: [12.1, 3.4, 0.7, 0.8, 3.7, 4.4, 1.3, 2.3, 3.8, -0.6, 4.5, -4.1],
    2006: [-4.3, 4.2, -0.3, 3.6, -1.6, -0.8, 0.2, -0.4, 1.6, -1.7, 1.9, 3.9],
    2007: [15.5, 0.3, -1.5, 1.4, 1.6, 3.8, -0.1, 10.5, -5.3, 1.9, -0.3, 26.4],
    2008: [-8.5, 1.9, 8.6, 4.1, 6.7, 4.7, 6.8, 10.2, 1.6, -3, 3.2, 8.1],
    2009: [44.8, 1.4, 9.8, 1.2, -2.7, 0.6, -0.1, -1.9, 4.9, -0.6, 4.2, 3.2],
    2010: [-5.2, 4, 5.3, -0.5, 10, 7.2, -4, 5.7, -6.8, 1.5, 5, 18.5],
    2011: [1.1, 2, -1, 4.6, 11.4, 0.4, 0.6, -4, 11.4, 2.6, 1.1, 1.1],
    2012: [10.5, -4.8, 1.6, 1.3, 0.3, 14, 1.8, 0.8, 4.2, -2.1, -1.5, -3.5],
    2013: [-0.6, 2, 2, -6.8, -2.1, 11.9, 0.2, -2.4, 1.5, -1.9, 0.7, 9.6],
    2014: [6.4, 1, 0.1, 3.5, 0.4, -0.7, -0.7, -1.4, 2.6, -0.9, 5.3, -0.9],
    2015: [12.5, 0.3, -4.5, -1.6, 0.2, 5.4, 8, 10.7, 7.7, 1.4, 2.6, 11.8],
    2016: [2.5, 7.5, 0.9, -1, 2.1, 19.3, -1.8, -2, -4, 1.2, -6.3, 3],
    2017: [-1.9, 2, 1.2, 1.1, 0.8, 2.7, 3.1, 1.5, -0.4, 0.8, 0.3, 9.2],
    2018: [2.4, -4.3, -0.4, -0.8, 1, 6.8, 0.8, 3.9, -4, 2.9, 1.7, -2.1],
    2019: [3.9, 2.6, 3, 0.3, 4.2, -0.1, -1.9, -0.2, 6.6, -4.7, 0.9, 8.8],
    2020: [7.6, -2, 10.7, 3.6, 2, 13.7, 4.4, -2.6, 10.6, -3.2, 15.5, 11.2],
    2021: [-8.8, -0.5, 5, -1, -6, -9.3, 3.3, 0.9, -2.6, -0.5, 3.6, 19.5],
    # 2022:[19.6,10.8,16.1,-5.9,-0.3,-6.8,-3.5,]
}

# df = pd.DataFrame(performanceMatrix).transpose()
# print(df)
# print(df.mean(0))

# monthsMean = df.mean(0)
# print(monthsMean / monthsMean.sum())


# rescaled: pd.Series = 1 + (monthsMean - monthsMean.min()) * 4 / (
#     monthsMean.max() - monthsMean.min()
# )
# rD = rescaled.round(2).to_dict()
# print(rD)


def rescale(values: pd.Series, m) -> pd.Series:
    r = 1 + (values - values.min()) * (m - 1) / (values.max() - values.min())
    return r


alphaWeights = {
    "TurnaroundTuesday": 5,
    "FridayGoldRush": 4,
    "InterestsOverWeekEnd": 2,
    "ShortSummer": 3,
    "EuroBoost": 2,
    "EuroBust": 3,
    "PreFOMCAnnouncementDrift": 5,
    "BuyTripleWitching": 3,
    "WindowDressing": 2,
    "SellTripleWitching": 3,
    # "ShortSuperstar",
    "TaxGameLONG": 3,
    "TaxGameSHORT": 3,
    "XMasRally": 3,
}


df = pd.Series(alphaWeights)

print(rescale(df, 5))
