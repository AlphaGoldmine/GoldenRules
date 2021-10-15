# import requests
# from dateutil.parser import parse
# from LoggingFramework import (
#     TradingActivityLogger,
#     Config,
#     Utility,
#     isTraded,
#     addTrade,
#     clearTrade,
# )


# class OandaBroker:
#     def __init__(
#         self, token=Config.oandaToken, url=Config.oandaUrl, accId=Config.accId
#     ):
#         self.__token = token
#         self.url = url
#         self.__accId = self.getAccountId() if accId == None else accId
#         self.__headerSpecific = {
#             "Authorization": self.__token,
#             "accountID": self.__accId,
#             "Accept-Datetime-Format": "RFC3339",
#         }

#     def getAccountId(self):
#         header = {
#             "Authorization": self.__token,
#             "Content-Type": "application/json",
#         }
#         return requests.get(self.url, headers=header).json()["accounts"][0]["id"]

#     def getOpenTrades(self):
#         url = f"{self.url}/{self.__accId}/openTrades"
#         return requests.get(url, headers=self.__headerSpecific).json()["trades"]

#     def getTradeRequest(self, brokerId):
#         url = f"{self.url}/{self.__accId}/trades/{brokerId}"
#         return requests.get(url, headers=self.__headerSpecific)

#     def getTrade(self, brokerId):
#         return self.getTradeRequest(brokerId).json()["trade"]

#     def getClosedTrades(self, brokerId) -> list:
#         url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
#         return requests.get(url, headers=self.__headerSpecific).json()["transaction"][
#             "tradesClosed"
#         ]

#     def getTransaction(self, brokerId):
#         url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
#         return requests.get(url, headers=self.__headerSpecific).json()["transaction"]

#     def getOrderRequest(self, brokerId):
#         url = f"{self.url}/{self.__accId}/orders/{brokerId}"
#         return requests.get(url, headers=self.__headerSpecific)

#     def getOrder(self, brokerId):
#         order = self.getOrderRequest(brokerId)
#         while order.status_code == 404:
#             order = self.getOrderRequest(brokerId)
#         return order.json()


# class TradeBook:
#     def __init__(self, algorithm) -> None:
#         self.algorithm = algorithm
#         self.broker = OandaBroker()
#         self.book = {}

#     def initializeTrade(self, alpha, order, orderEvent):
#         self.book[alpha] = {
#             "symbol": str(order.Symbol),
#             "alpha": alpha,
#             "currentUnits": 0.0,
#             "state": "OPEN",
#             "oTime": str(
#                 order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)
#                 if order.LastFillTime is not None
#                 else self.algorithm.Time
#             ),
#             "oPrice": orderEvent.FillPrice,
#             "initialUnits": 0.0,
#             "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
#             "currency": order.PriceCurrency,
#             "oBrokerId": [],
#             "fees": orderEvent.OrderFee.Value.Amount,
#             "unrealizedPL": 0.0,
#             "marginUsed": 0.0,
#             "financing": 0.0,
#             "realizedPL": 0.0,
#             "cBrokerId": [],
#         }

#     def openTradeBook(self, order, orderEvent):
#         tags = Utility.splitTag(order.Tag)
#         alpha = tags[1]

#         for brokerId in order.BrokerId:
#             _ = self.broker.getOrder(brokerId)["order"]

#             alphasToClose = set()
#             if "tradeOpenedID" in _:
#                 trade = self.broker.getTrade(_["tradeOpenedID"])
#                 if alpha not in self.book:
#                     self.initializeTrade(alpha, order, orderEvent)
#                 self.addTrade(alpha, trade)
#                 TradingActivityLogger.pushUpdateTrade(self.book[alpha])

#             if "tradeClosedIDs" in _:
#                 for brokerId in _["tradeClosedIDs"]:
#                     trade = self.broker.getTrade(brokerId)
#                     alpha = self.getAlpha(trade)
#                     if alpha is not None:
#                         self.copyIdToClosed(alpha, trade)
#                         self.removeTradesFromOpenTradeList(alpha, [trade])
#                         alphasToClose.add(alpha)

#                 for a in alphasToClose:
#                     self.fullUpdateAlpha(a, orderEvent)
#                     TradingActivityLogger.pushUpdateTrade(self.book[a])
#                     self.popAlphaIfNoOpenTrades(a)

#     def getAlpha(self, trade):
#         """itereate over tradebook["oBrokerId] to look for match in alpha - get alpha"""
#         for alpha in self.book:
#             if int(trade["id"]) in self.book[alpha]["oBrokerId"]:
#                 return alpha

#     def removeTradesFromOpenTradeList(self, alpha, trades):
#         [self.book[alpha]["oBrokerId"].remove(int(trade["id"])) for trade in trades]

#     def copyIdToClosed(self, alpha, trade):
#         self.book[alpha]["cBrokerId"] = list(
#             set(self.book[alpha]["cBrokerId"] + [int(trade["id"])])
#         )

#     def fullUpdateAlpha(self, alpha, orderEvent):
#         self.updateAlpha(alpha)
#         if not self.book[alpha]["oBrokerId"]:
#             self.liquidateAlpha(alpha, orderEvent)
#             clearTrade(alpha)

#     def popAlphaIfNoOpenTrades(self, alpha):
#         if not self.book[alpha]["oBrokerId"]:
#             self.book.pop(alpha)
#             clearTrade(alpha)

#     def liquidateAlpha(self, alpha, orderEvent):
#         self.book[alpha]["marginUsed"] = 0
#         self.book[alpha]["unrealizedPL"] = 0
#         self.book[alpha]["state"] = "CLOSED"
#         self.book[alpha]["cTime"] = str(self.getLatestClosingTime(alpha))
#         self.book[alpha]["cPrice"] = self.getAvgClosingPrice(alpha)
#         try:
#             self.book[alpha]["fees"] += orderEvent.OrderFee.Value.Amount
#         except:
#             self.book[alpha]["fees"] += 0

#     def getAvgClosingPrice(self, alpha):
#         sumUnits = 0.0
#         wPrice = 0.0
#         for id in self.book[alpha]["cBrokerId"]:
#             t = self.broker.getTrade(id)
#             q = float(t["initialUnits"])
#             p = float(t["averageClosePrice"])
#             wPrice += p * q
#             sumUnits += q
#         return round(wPrice / sumUnits, 8)

#     def getLatestClosingTime(self, alpha):
#         id = max(self.book[alpha]["cBrokerId"])
#         return (
#             parse(self.broker.getTrade(id)["closeTime"])
#             .astimezone(Config.ny)
#             .replace(tzinfo=None)
#         )

#     def updateAlpha(self, alpha):
#         """update all trades for an alpha with trade information from broker"""
#         setter = {
#             "realizedPL": 0,
#             "marginUsed": 0,
#             "unrealizedPL": 0,
#             "currentUnits": 0,
#             "financing": 0,
#             "initialUnits": 0,
#         }
#         if self.book[alpha]["oBrokerId"]:
#             for id in self.book[alpha]["oBrokerId"]:
#                 t = self.broker.getTrade(id)
#                 setter["marginUsed"] += float(t["marginUsed"])
#                 setter["unrealizedPL"] += float(t["unrealizedPL"])
#                 setter["currentUnits"] += float(t["currentUnits"])
#                 setter["initialUnits"] += float(t["initialUnits"])
#                 setter["financing"] += float(t["financing"])

#         if self.book[alpha]["cBrokerId"]:
#             for id in self.book[alpha]["cBrokerId"]:
#                 t = self.broker.getTrade(id)
#                 setter["realizedPL"] += float(t["realizedPL"])
#                 setter["financing"] += float(t["financing"])
#                 setter["currentUnits"] += float(t["currentUnits"])
#                 setter["initialUnits"] += float(t["initialUnits"])

#         self.book[alpha]["realizedPL"] = setter["realizedPL"]
#         self.book[alpha]["marginUsed"] = setter["marginUsed"]
#         self.book[alpha]["unrealizedPL"] = setter["unrealizedPL"]
#         self.book[alpha]["currentUnits"] = setter["currentUnits"]
#         self.book[alpha]["initialUnits"] = setter["initialUnits"]
#         self.book[alpha]["financing"] = setter["financing"]

#     def addTrade(self, alpha, trade):
#         self.book[alpha]["oBrokerId"] = list(
#             set(self.book[alpha]["oBrokerId"] + [int(trade["id"])])
#         )
#         self.book[alpha]["currentUnits"] += float(trade["currentUnits"])
#         self.book[alpha]["initialUnits"] += float(trade["initialUnits"])
#         self.book[alpha]["marginUsed"] += float(trade["marginUsed"])
#         self.book[alpha]["unrealizedPL"] += float(trade["unrealizedPL"])
#         self.book[alpha]["financing"] += float(trade["financing"])
#         self.book[alpha]["realizedPL"] += float(trade["realizedPL"])

#     def syncDB(self):
#         """Synchronizing DB with the book"""
#         openTrades = self.getOpenTradesDB()
#         if not openTrades:
#             self.algorithm.Debug("No open Trades in DB")
#             return

#         for a in openTrades:
#             alpha = a["alpha"]
#             skip = ["algoId", "oOrderId", "cOrderId"]
#             self.book[alpha] = {k: v for k, v in a.items() if k not in skip}

#             self.algorithm.Debug(self.book[alpha])
#             tradesToClose = []
#             for o in self.book[alpha]["oBrokerId"]:
#                 # self.algorithm.Debug(self.broker.getTradeRequest(o).json())
#                 t = self.broker.getTrade(o)

#                 if t["state"] == "CLOSED":
#                     self.copyIdToClosed(alpha, t)
#                     tradesToClose.append(t)

#             # if in oBrokerId are trades with the status "CLOSED" then pop them
#             if tradesToClose:
#                 self.removeTradesFromOpenTradeList(alpha, tradesToClose)

#             self.fullUpdateAlpha(alpha, 0)
#             TradingActivityLogger.pushUpdateTrade(self.book[alpha])

#             # If no open trades alpha will be poped from the book.
#             self.popAlphaIfNoOpenTrades(alpha)

#         self.algorithm.Debug("Database Synchronized")

#     def getOpenTradesDB(self):
#         headers = {"apiKey": Config.apiKey, "Content-Type": "json"}
#         return requests.get(Config.getTradebookUrl, headers=headers).json()
