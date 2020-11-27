import pandas as pd
import json
import requests
from apiSecrets import oandaTocken
from LoggingFramework import TradingActivityLogger, Config, Utility

class OandaBroker:
    url = "https://api-fxpractice.oanda.com/v3/accounts"
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.__token = token
        self.__accId = self.getAccountId()
        self.headerSpecific = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        self.algorithm.Debug(self.headerSpecific)
    
    def getAccountId(self):
        header = {
            "Authorization": self.__token,
            'Content-Type': 'application/json',
        }
        return json.loads(self.algorithm.Download(self.url, header))["accounts"][0]["id"]

    def getOpenTrades(self):
        url = f"{self.url}/{self.__accId}/openTrades"
        return json.loads(self.algorithm.Download(url, self.headerSpecific))["trades"]
    
    def getTradeRequest(self, brokerId):
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return json.loads(self.algorithm.Download(url, self.headerSpecific))

    def getTrade(self, brokerId):
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return json.loads(self.algorithm.Download(url, self.headerSpecific))["trade"]
    
    def getClosedTrades(self, brokerId) -> list:
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return json.loads(self.algorithm.Download(url, self.headerSpecific))["transaction"]["tradesClosed"]
    
    def getTransaction(self, brokerId):
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return json.loads(self.algorithm.Download(url, self.headerSpecific))["transaction"]
    
    def getOrder(self, brokerId):
        url = f"{self.url}/{self.__accId}/orders/{brokerId}"
        try:
            trade = requests.get(url, headers=self.headerSpecific)
            self.algorithm.Debug(trade)
            return json.loads(self.algorithm.Download(url, self.headerSpecific))["order"]
        except:
            self.algorithm.Debug(url)

    def getTrades(self, brokerId) -> dict:
        trades = {}
        tradeIds = []
        transaction = self.getTransaction(brokerId)
        if "tradeOpened" in transaction:
            tradeIds.append(transaction["tradeOpened"]["tradeID"])
        if "tradeReduced" in transaction:
            tradeIds.append(transaction["tradeReduced"]["tradeID"])
        if "tradesClosed" in transaction:
            for trade in transaction["tradesClosed"]:
                tradeIds.append(trade["tradeID"])
        for tradeId in tradeIds:
            trades[int(tradeId)] = self.getTrade(tradeId)
        return trades


class TradeBook:
    summables = [
        "currentUnits",
        "unrealizedPL",
        "marginUsed",
        "financing",
        "realizedPL",
    ]
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.broker = OandaBroker(self.algorithm, token)
        self.tradeBook = {}
    
    def initialize(self, alpha, order, orderEvent):
        self.tradeBook[alpha] = {
            "symbol": order.Symbol,
            "alpha": alpha,
            "currentUnits": order.Quantity,
            "state": "OPEN",
            "oTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            "oPrice": orderEvent.FillPrice,
            "initialUnits": order.Quantity,
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "currency": order.PriceCurrency,
            "oOrderId": [order.Id],
            "oBrokerId": order.BrokerId,
            "fees": orderEvent.OrderFee.Value.Amount,
            "unrealizedPL": 0,
            "marginUsed": 0,
            "financing": 0,
            "realizedPL": 0,
            "cTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else self.algorithm.Time,
            "cPrice": 0.0,
            "cOrderId": [0],
            "cBrokerId": [0],
        }
        self.algorithm.Debug([x for x in self.tradeBook[alpha].items()])

    def getOpenTradesDB(self):
        #TODO #26
        return dict
    
    def updateTradeBook(self):
        #connect to broker and get all open positions
        trades = {int(trade["id"]): trade for trade in self.broker.getOpenTrades()}

        for alpha in self.tradeBook:
            brokerIds = self.tradeBook[alpha]["oBrokerId"]
            closedTrades = {}
            openTrades = {}
            for brokerId in brokerIds:
                if brokerId in trades:
                    if "closingTransactionIDs" in trades[brokerId]:
                        self.tradeBook[alpha]["cBrokerId"] = list(map(int, trades[brokerId]["closingTransactionIDs"]))
                    openTrades.update({brokerId:trades.pop(brokerId)})
                else:
                    # what if closed trade is not reflected during updateTradeBook?
                    closedTrades.update({brokerId:self.broker.getTrade(brokerId)})
            
            for col in self.summables:
                self.tradeBook[alpha][col] = sum([int(x[col]) for x in openTrades])
        

        # TODO #36 if open trade is not in the book during updateTradeBook
        if not trades:
            pass

    def openTradeBook(self, order, orderEvent):
        tags = Utility.splitTag(order.Tag)
        alpha = tags[1]

        spl = Config.emergencySplit.findall(tags[0])
        if not spl:
            action = tags[0]
        else:
            action = spl[0]
        

        # open position
        if action == "Entry" or self.algorithm.Portfolio[order.Symbol].Invested:
            if alpha not in self.tradeBook:
                self.openNewTrade(alpha, order, orderEvent)
            else:
                self.openNewTrade(alpha, order, orderEvent)
        else:
        # TODO #38 Create close trade logic
            self.closeTrade(alpha, order, orderEvent)

        # TODO #25
    
    def updateTrade(self, alpha, order, orderEvent):
        
        ...
    

    def openNewTrade(self, alpha, order, orderEvent):
        self.initialize(alpha, order, orderEvent)
        print("HalloNewTrade")
        for brokerId in order.BrokerId:
            tradeId = self.broker.getOrder(brokerId)["tradeOpenedID"]
            trade = self.broker.getTrade(tradeId)
            self.tradeBook[alpha]["marginUsed"] += float(trade["marginUsed"])

        TradingActivityLogger.pushUpdateTrade(self.algorithm, self.tradeBook[alpha])
        
    def closeTrade(self, alpha, order, orderEvent):
        trades = {}
        for brokerId in order.BrokerId:
            trades.update(self.broker.getTrades(brokerId))
        
        if alpha in self.tradeBook:
            self.tradeBook[alpha]["state"] = "CLOSED"
            self.tradeBook[alpha]["currentUnits"] = 0
            self.tradeBook[alpha]["marginUsed"] = 0
            self.tradeBook[alpha]["fees"] += orderEvent.OrderFee.Value.Amount
            
            if self.tradeBook[alpha]["cBrokerId"] != [0]:
                self.tradeBook[alpha]["cOrderId"] += [order.Id]
                self.tradeBook[alpha]["cBrokerId"] += order.BrokerId
            else:
                self.tradeBook[alpha]["cOrderId"] = [order.Id]
                self.tradeBook[alpha]["cBrokerId"] = order.BrokerId

            self.tradeBook[alpha]["cPrice"] = orderEvent.FillPrice
            self.tradeBook[alpha]["cTime"] = order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)
            
            for trade in trades:
                self.tradeBook[alpha]["realizedPL"] += float(trade["realizedPL"])
                self.tradeBook[alpha]["financing"] += float(trade["financing"])
                self.tradeBook[alpha]["unrealizedPL"] += float(trade["unrealizedPL"])
            
            TradingActivityLogger.pushUpdateTrade(self.algorithm, order, orderEvent, self.tradeBook[alpha])
            
            self.tradeBook.pop(alpha)
        else:
            return
            # check if db dont have this open position
            openTrades = pd.DataFrame(json.loads(self.getOpenTradesDB())["rows"])
            if alpha in list(openTrades["alpha"]):
                # if yes, use broker ids to take data from closed trades
                for brokerId in order.BrokerId:
                    closedTrades = self.broker.getClosedTrades(brokerId)
                    #TODO #27
                    # push closed trade - new trade essentially
            else:
                self.tradeBook.pop(alpha)
    
    def upscaleTrade(self, alpha, order, orderEvent):
        # openTrade (upscaleTrade)
        holdings = {}
        for holdingId in self.tradeBook[alpha]["oBrokerId"]:
            holdings.update({holdingId: self.broker.getTrade(holdingId)})
        
        trades = {}
        for brokerId in order.BrokerId:
            trades.update(self.broker.getTrades(brokerId))
            if brokerId in trades:
                # TODO #31 create logic in updateTrade for a situation when position is flipped LONG/SHORT
                pass
        
        summables = [
            "currentUnits",
            "unrealizedPL",
            "marginUsed",
            "financing",
            "realizedPL",
        ]
        for col in summables:
            self.tradeBook[alpha][col] = sum([int(x[col]) for x in holdings]) + sum(int(x[col]) for x in trades)

        avgPriceTrades = sum([abs(int(x["initialUnits"]))*x["price"] for x in trades])
        avgPriceHoldings = self.tradeBook[alpha]["oPrice"] * self.tradeBook[alpha]["initialUnits"]
        self.tradeBook[alpha]["oPrice"] = (avgPriceHoldings + avgPriceTrades) / self.tradeBook[alpha]["currentUnits"]
        self.tradeBook[alpha]["oOrderId"] += [order.Id]
        self.tradeBook[alpha]["oBrokerId"] += [*trades]
        

        averagebles = [
            "cPrice",
        ]

        setables = [
            "state",
            "cTime",
        ]
    
    def downscaleTrade(self, alpha):
        # TODO #32 Create logic for downscaling
        pass