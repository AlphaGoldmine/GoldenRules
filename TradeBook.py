import requests
from dateutil.parser import parse
from apiSecrets import oandaTocken, apiKey
from LoggingFramework import TradingActivityLogger, Config, Utility

class OandaBroker:
    url = "https://api-fxpractice.oanda.com/v3/accounts"
    def __init__(self, token, accId=None):
        self.__token = token
        self.__accId = self.getAccountId() if accId == None else accId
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
    def __init__(self, algorithm, token) -> None:
        self.algorithm = algorithm
        self.broker = OandaBroker(token)
        self.book = {}
    
    def initializeTrade(self, alpha, order, orderEvent):
        self.book[alpha] = {
            "symbol": order.Symbol,
            "alpha": alpha,
            "currentUnits": 0.0,
            "state": "OPEN",
            "oTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            "oPrice": orderEvent.FillPrice,
            "initialUnits": 0.0,
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "currency": order.PriceCurrency,
            "oBrokerId": [],
            "fees": orderEvent.OrderFee.Value.Amount,
            "unrealizedPL": 0.0,
            "marginUsed": 0.0,
            "financing": 0.0,
            "realizedPL": 0.0,
            # need to implement api if cTime is zero push null to db
            # "cTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            # "cPrice": 0,
            "cBrokerId": [],
        }
    
    def openTradeBook(self, order, orderEvent):
        tags = Utility.splitTag(order.Tag)
        alpha = tags[1]

        for brokerId in order.BrokerId:
            _ = self.broker.getOrder(brokerId)["order"]

            if "tradeOpenedID" in _:
                trade = self.broker.getTrade(_["tradeOpenedID"])
                if alpha not in self.book:
                    self.initializeTrade(alpha, order, orderEvent)
                self.addTrade(alpha, trade)
                TradingActivityLogger.pushUpdateTrade(self.book[alpha])
            
            if "tradeClosedIDs" in _:
                alphasToClose = []
                for brokerId in _["tradeClosedIDs"]:
                    trade = self.broker.getTrade(brokerId)
                    alpha = self.getAlpha(trade)
                    if alpha is not None:
                        self.copyIdToClosed(alpha, trade)
                        self.removeTradesFromOpenTradeList(alpha, [trade])
                        alphasToClose.append(alpha)
                [self.closeTrades(a, orderEvent) for a in set(alphasToClose)]
    
    def getAlpha(self, trade):
        """itereate over tradebook["oBrokerId] to look for match in alpha - get alpha"""
        for alpha in self.book:
            if int(trade["id"]) in self.book[alpha]["oBrokerId"]: return alpha

    def removeTradesFromOpenTradeList(self, alpha, trades):
        [self.book[alpha]["oBrokerId"].remove(int(trade["id"])) for trade in trades]

    def copyIdToClosed(self, alpha, trade):
        self.book[alpha]["cBrokerId"] = list(set(self.book[alpha]["cBrokerId"] + [int(trade["id"])]))

    def closeTrades(self, alpha, orderEvent):
        if not self.book[alpha]["oBrokerId"]:
            self.liquidateAlpha(alpha, orderEvent)
            TradingActivityLogger.pushUpdateTrade(self.book[alpha])
            self.book.pop(alpha)
        else:
            self.updateAlphaWithOpenTrades(alpha)
            self.updateAlphaWithClosedTrades(alpha)
            TradingActivityLogger.pushUpdateTrade(self.book[alpha])
    
    def updateAlphaWithOpenTrades(self, alpha):
        setter = {"marginUsed": 0,"unrealizedPL": 0,"currentUnits": 0,"financing": 0}
        for brokerId in self.book[alpha]["oBrokerId"]:
            trade = self.broker.getTrade(brokerId)
            setter["marginUsed"] += float(trade["marginUsed"])
            setter["unrealizedPL"] += float(trade["unrealizedPL"])
            setter["currentUnits"] += float(trade["currentUnits"])
            setter["financing"] += float(trade["financing"])
        self.book[alpha]["marginUsed"] = setter["marginUsed"]
        self.book[alpha]["unrealizedPL"] = setter["unrealizedPL"]
        self.book[alpha]["currentUnits"] = setter["currentUnits"]
        self.book[alpha]["financing"] = setter["financing"]

    def liquidateAlpha(self, alpha, orderEvent):
        self.book[alpha]["marginUsed"] = 0
        self.book[alpha]["unrealizedPL"] = 0
        self.book[alpha]["currentUnits"] = 0
        self.book[alpha]["state"] = "CLOSED"
        self.book[alpha]["cTime"] = self.getLatestClosingTime(alpha)
        self.book[alpha]["cPrice"] = self.getAvgClosingPrice(alpha)
        try:
            self.book[alpha]["fees"] += orderEvent.OrderFee.Value.Amount
        except:
            self.book[alpha]["fees"] += 0
        self.updateAlphaWithClosedTrades(alpha)
    
    def getAvgClosingPrice(self, alpha):
        sumUnits = 0.0
        wPrice = 0.0
        for id in self.book[alpha]["cBrokerId"]:
            t = self.broker.getTrade(id)
            q = float(t["initialUnits"])
            p = float(t["averageClosePrice"])
            wPrice += p*q
            sumUnits += q
        return round(wPrice/sumUnits, 8)

    def getLatestClosingTime(self, alpha):
        id = max(self.book[alpha]["cBrokerId"])
        return parse(self.broker.getTrade(id)["closeTime"]).astimezone(Config.ny).replace(tzinfo=None)
    
    def updateAlphaWithClosedTrades(self, alpha):
        setter = {"financing":0,"realizedPL":0}
        for brokerId in self.book[alpha]["cBrokerId"]:
            trade = self.broker.getTrade(brokerId)
            setter["realizedPL"] += float(trade["realizedPL"])
            setter["financing"] += float(trade["financing"])
        self.book[alpha]["realizedPL"] = setter["realizedPL"]
        self.book[alpha]["financing"] += setter["financing"]


    def addTrade(self, alpha, trade):
        self.book[alpha]["oBrokerId"] = list(set(self.book[alpha]["oBrokerId"] + [int(trade["id"])]))
        self.book[alpha]["currentUnits"] += float(trade["currentUnits"])
        self.book[alpha]["initialUnits"] += float(trade["initialUnits"])
        self.book[alpha]["marginUsed"] += float(trade["marginUsed"])
        self.book[alpha]["unrealizedPL"] += float(trade["unrealizedPL"])
        self.book[alpha]["financing"] += float(trade["financing"])
        self.book[alpha]["realizedPL"] += float(trade["realizedPL"])
        
        # Need to get average price, but i think i can get it from Lean
        # Update Lean can only do it for positions not for trades
        # so fuck it, will be the first entry price
    

    def syncDB(self):
        """Synchronizing DB with the book"""
        openTrades = self.getOpenTradesDB()
        if not openTrades:
            self.algorithm.Debug("No open Trades in DB")
            return

        for a in openTrades:
            alpha = a["alpha"]
            skip = ["userid", "oorderid", "corderid"]
            self.book[alpha] = {Config.camelCase[k]:v for k,v in a.items() if k not in skip}
            

            tradesToClose = []
            for o in self.book[alpha]["oBrokerId"]:
                t = self.broker.getTrade(o)

                if t["state"] == "CLOSED":
                    self.copyIdToClosed(alpha, t)
                    tradesToClose.append(t)
            
            # if in oBrokerId are trades with the status "CLOSED" then pop them
            if tradesToClose: self.removeTradesFromOpenTradeList(alpha, tradesToClose)

            self.updateAlphaWithOpenTrades(alpha)

            # if at least one closed trade exists, alpha will be updated with it
            if self.book[alpha]["cBrokerId"]: self.updateAlphaWithClosedTrades(alpha)
            
            # if oBrokerId list is empty, then alpha needs to be liquidated
            if not self.book[alpha]["oBrokerId"]: 
                self.liquidateAlpha(alpha, 0)
            
            TradingActivityLogger.pushUpdateTrade(self.book[alpha])
            
            # if alpha is liquidated drop it from book. Need a double check to be sure
            if not self.book[alpha]["oBrokerId"]: 
                self.book.pop(alpha)

    def getOpenTradesDB(self):
        headers = {
            "apiKey": apiKey,
            "Content-Type": "json"
        }
        return requests.get(Config.getTradebookUrl, headers=headers).json()
