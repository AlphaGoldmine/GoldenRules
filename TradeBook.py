from datetime import datetime
import requests
from apiSecrets import oandaTocken, apiKey
from LoggingFramework import TradingActivityLogger, Config, Utility

class OandaBroker:
    url = "https://api-fxpractice.oanda.com/v3/accounts"
    def __init__(self, token):
        self.__token = token
        self.__accId = self.getAccountId()
        self.__headerSpecific = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
    
    def getAccountId(self):
        header = {
            "Authorization": self.__token,
            'Content-Type': 'application/json',
        }
        return requests.get(self.url, headers=header).json()["accounts"][0]["id"]

    def getOpenTrades(self):
        url = f"{self.url}/{self.__accId}/openTrades"
        return requests.get(url, headers=self.__headerSpecific).json()["trades"]
    
    def getTradeRequest(self, brokerId):
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return requests.get(url, headers=self.__headerSpecific)

    def getTrade(self, brokerId):
        return self.getTradeRequest(brokerId).json()["trade"]
    
    def getClosedTrades(self, brokerId) -> list:
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return requests.get(url, headers=self.__headerSpecific).json()["transaction"]["tradesClosed"]
    
    def getTransaction(self, brokerId):
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return requests.get(url, headers=self.__headerSpecific).json()["transaction"]
    
    def getOrderRequest(self, brokerId):
        url = f"{self.url}/{self.__accId}/orders/{brokerId}"
        return requests.get(url, headers=self.__headerSpecific)
    
    def getOrder(self, brokerId):
        order = self.getOrderRequest(brokerId)
        while order.status_code == 404:
            order = self.getOrderRequest(brokerId)
        return order.json()

class TradeBook:
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.broker = OandaBroker(token)
        self.tradeBook = {}
        self.syncDB()
        self.algorithm.Debug(self.tradeBook)

    def syncDB(self):
        openTrades = self.getOpenTradesDB()
        if not openTrades:
            self.algorithm.Debug("Database has no OPEN trades, no update needed")
            return
        for o in openTrades:
            self.tradeBook[o["alpha"]] = {k:v for k,v in o.items() if k != "userid"}
        self.updateTradeBook()
    
    def getOpenTradesDB(self):
        headers = {
            "apiKey": apiKey,
            "Content-Type": "json"
        }
        return requests.get(Config.getTradebookUrl, headers=headers).json()
    
    def initializeTrade(self, alpha, order, orderEvent):
        self.tradeBook[alpha] = {
            "symbol": order.Symbol,
            "alpha": alpha,
            "currentUnits": 0,
            "state": "OPEN",
            "oTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            "oPrice": orderEvent.FillPrice,
            "initialUnits": order.Quantity,
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "currency": order.PriceCurrency,
            "oOrderId": [order.Id],
            "oBrokerId": [],
            "fees": orderEvent.OrderFee.Value.Amount,
            "unrealizedPL": 0,
            "marginUsed": 0,
            "financing": 0,
            "realizedPL": 0,
            "cTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            "cPrice": 0.0,
            "cOrderId": [],
            "cBrokerId": [],
        }

    def getOpenTradeIds(self, alpha):
        openTrades = []
        for i in self.tradeBook[alpha]["oBrokerId"]:
            t = self.broker.getTrade(i)
            if t["state"] == "OPEN": 
                openTrades.append(t["id"])
            else:
                self.tradeBook[alpha]["cBrokerId"] = list(set(self.tradeBook[alpha]["cBrokerId"] + [t["id"]]))
        return openTrades

    def updateTradeBook(self):
        alphasToDrop = []
        for alpha in self.tradeBook:
            openTrades = self.getOpenTradeIds(alpha)
            # openTrades = list(set(self.tradeBook[alpha]["oBrokerId"]) - set(self.tradeBook[alpha]["cBrokerId"]))
            if not openTrades:
                self.liquidateAlpha(alpha, 0, 0)
                alphasToDrop.append(alpha)
                continue
            self.updateOpenAlpha(alpha, openTrades)
            self.downscaleAlph(alpha)
            TradingActivityLogger.pushUpdateTrade(self.tradeBook[alpha])
        [self.tradeBook.pop(alpha) for alpha in alphasToDrop]

    def openTradeBook(self, order, orderEvent):
        tags = Utility.splitTag(order.Tag)
        alpha = tags[1]

        for brokerId in order.BrokerId:
            _ = self.broker.getOrder(brokerId)["order"]

            if "tradeOpenedID" in _:
                trade = self.broker.getTrade(_["tradeOpenedID"])
                if alpha not in self.tradeBook:
                    self.initializeTrade(alpha, order, orderEvent)
                self.addTrade(alpha, order, orderEvent, trade)
                TradingActivityLogger.pushUpdateTrade(self.tradeBook[alpha])
            
            if "tradeClosedIDs" in _:
                for brokerId in _["tradeClosedIDs"]:
                    trade = self.broker.getTrade(brokerId)
                    self.addIdToClosed(order, trade)
                self.closeTrades(order, orderEvent)
        
    
    def addTrade(self, alpha, order, orderEvent, trade):
        self.tradeBook[alpha]["oOrderId"] = list(set(self.tradeBook[alpha]["oOrderId"] + [order.Id]))
        self.tradeBook[alpha]["oBrokerId"] = list(set(self.tradeBook[alpha]["oBrokerId"] + [trade["id"]]))
        self.tradeBook[alpha]["currentUnits"] += float(trade["currentUnits"])
        self.tradeBook[alpha]["marginUsed"] += float(trade["marginUsed"])
        self.tradeBook[alpha]["unrealizedPL"] += float(trade["unrealizedPL"])
        self.tradeBook[alpha]["financing"] += float(trade["financing"])
        self.tradeBook[alpha]["realizedPL"] += float(trade["realizedPL"])
        
        # Need to get average price, but i think i can get it from Lean
        # Update Lean can only do it for positions not for trades
        # so fuck it, will be the first entry price
    
    def addIdToClosed(self, order, trade):
        for alpha in self.tradeBook:
            if trade["id"] not in self.tradeBook[alpha]["oBrokerId"]: continue
            if trade["state"] == "CLOSED":
                self.tradeBook[alpha]["cOrderId"] = list(set(self.tradeBook[alpha]["cOrderId"] + [order.Id]))
                self.tradeBook[alpha]["cBrokerId"] = list(set(self.tradeBook[alpha]["cBrokerId"] + [trade["id"]]))

    def closeTrades(self, order, orderEvent):
        alphasToDrop = []
        for alpha in self.tradeBook:
            openTrades = self.getOpenTradeIds()
            if not openTrades:
                self.liquidateAlpha(alpha, order, orderEvent)
                alphasToDrop.append(alpha)
                continue
            self.updateOpenAlpha(alpha, openTrades)
            self.downscaleAlpha(alpha)
            TradingActivityLogger.pushUpdateTrade(self.tradeBook[alpha])
        [self.tradeBook.pop(alpha) for alpha in alphasToDrop]
        
    def liquidateAlpha(self, alpha, order, orderEvent):
        self.tradeBook[alpha]["marginUsed"] = 0
        self.tradeBook[alpha]["unrealizedPL"] = 0
        self.tradeBook[alpha]["currentUnits"] = 0
        self.tradeBook[alpha]["state"] = "CLOSED"
        try:
            self.tradeBook[alpha]["cPrice"] = orderEvent.FillPrice
            self.tradeBook[alpha]["cTime"] = order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time
            self.tradeBook[alpha]["fees"] += orderEvent.OrderFee.Value.Amount
        except:
            self.tradeBook[alpha]["fees"] += 0
            self.tradeBook[alpha]["cPrice"] = self.tradeBook[alpha]["0Price"]
            self.tradeBook[alpha]["cTime"] = datetime.datetime.now()

        self.tradeBook[alpha]["financing"] = 0
        self.downscaleAlpha(alpha)
        TradingActivityLogger.pushUpdateTrade(self.tradeBook[alpha])
            
    def updateOpenAlpha(self, alpha, openTrades):
        setter = {"marginUsed": 0,"unrealizedPL": 0,"currentUnits": 0,"financing": 0}
        for brokerId in openTrades:
            trade = self.broker.getTrade(brokerId)
            try:
                setter["marginUsed"] += float(trade["marginUsed"])
                setter["unrealizedPL"] += float(trade["unrealizedPL"])
                setter["currentUnits"] += float(trade["currentUnits"])
                setter["financing"] += float(trade["financing"])
            except:
                setter["marginUsed"] += 0
                setter["unrealizedPL"] += 0
                setter["currentUnits"] += 0
                setter["financing"] += float(trade["financing"])
        self.tradeBook[alpha]["marginUsed"] = setter["marginUsed"]
        self.tradeBook[alpha]["unrealizedPL"] = setter["unrealizedPL"]
        self.tradeBook[alpha]["currentUnits"] = setter["currentUnits"]
        self.tradeBook[alpha]["financing"] = setter["financing"]
    
    def downscaleAlpha(self, alpha):
        setter = {"financing":0,"realizedPL":0}
        for brokerId in self.tradeBook[alpha]["cBrokerId"]:
            trade = self.broker.getTrade(brokerId)
            setter["realizedPL"] += float(trade["realizedPL"])
            setter["financing"] += float(trade["financing"])
        self.tradeBook[alpha]["realizedPL"] = setter["realizedPL"]
        self.tradeBook[alpha]["financing"] += setter["financing"]