import requests
import pandas as pd
import json
import os
from apiSecrets import oandaTocken
from LoggingFramework import TradingActivityLogger, Config, Utility

class OandaBroker:
    url = "https://api-fxpractice.oanda.com/v3/accounts"
    def __init__(self, token):
        self.__token = token
        self.__accId = self.getAccountId()
        self.headerSpecific = {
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
        return requests.get(url, headers=self.headerSpecific).json()["trades"]
    
    def getTradeRequest(self, brokerId):
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return requests.get(url, headers=self.headerSpecific).json()

    def getTrade(self, brokerId):
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return requests.get(url, headers=self.headerSpecific).json()["trade"]
    
    def getClosedTrades(self, brokerId) -> list:
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return requests.get(url, headers=self.headerSpecific).json()["transaction"]["tradesClosed"]
    
    def getTransaction(self, brokerId):
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return requests.get(url, headers=self.headerSpecific).json()["transaction"]
    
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
    file = "TradeBook.json"

    summables = [
        "currentUnits",
        "unrealizedPL",
        "marginUsed",
        "financing",
        "realizedPL",
    ]
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.broker = OandaBroker(token)
        self.tradeBook = {}
    
    def openTradeBook(self, alpha, order, orderEvent):
        self.tradeBook[alpha] = {
            "symbol": order.Symbol,
            "alpha": alpha,
            "currentUnits": order.Quantity,
            "state": "OPEN",
            "oTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None),
            "oPrice": orderEvent.FillPrice,
            "initialUnits": order.Quantity,
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "currency": order.PriceCurrency,
            "oOrderId": [order.Id],
            "oBrokerId": order.BrokerId,
            "unrealizedPL": 0,
            "marginUsed": 0,
            "financing": 0,
            "realizedPL": 0,
            "cTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None),
            "cPrice": 0.0,
            "cOrderId": [0],
            "cBrokerId": [0],
        }

    def getOpenTradesFile(self):
        #TODO #23
        if os.path.isfile(self.file):
            with open(self.file, "r") as f:
                return json.load(f)
    
    def writeOpenTradesFile(self, ids=0):
        #TODO #23
        trades = {
            "FridayGoldRush": ids,
            "TurnaroundTuesday": [555555555],
        }
        with open(self.file, 'w') as file:
            json.dump(trades, file)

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
                    if "closingTransactionIDs" not in trades[brokerId]:
                        if int(trades[brokerId]["closingTransactionIDs"]) not in self.tradeBook[alpha]["cBrokerId"]:
                            self.tradeBook[alpha]["cBrokerId"] += list(map(int, trades[brokerId]["closingTransactionIDs"]))
                    
                    openTrades.update({brokerId:trades.pop(brokerId)})
                else:
                    # what if closed trade is not reflected during updateTradeBook?
                    pass
            
            for col in self.summables:
                self.tradeBook[alpha][col] = sum([int(x[col]) for x in openTrades])
        

        # TODO #36 if open trade is not in the book during updateTradeBook
        if not trades:
            pass

    def updateTradeQC(self, order, orderEvent):
        tags = Utility.splitTag(order.Tag)
        alpha = tags[1]

        spl = Config.emergencySplit.findall(tags[0])
        if not spl:
            action = tags[0]
        else:
            action = spl[0]
        

        # open position
        if action == "Entry" or self.algorithm.Portfolio[order.Symbol].Invested:
            self.openNewTradeQC(alpha, order, orderEvent)
        else:
        # TODO #38 Create close trade logic
            self.closeTradeQC(alpha, order, orderEvent)

        # TODO #25
    

    def openNewTradeQC(self, alpha, order, orderEvent):
        self.openTradeBook(alpha, order, orderEvent)

        for brokerId in order.BrokerId:
            trade = self.broker.getTrade(brokerId)
            self.tradeBook[alpha]["marginUsed"] += int(trade["marginUsed"])

        TradingActivityLogger.pushUpdateTrade(self.algorithm, self.tradeBook[alpha])
        
    def closeTradeQC(self, alpha, order, orderEvent):
        trades = {}
        for brokerId in order.BrokerId:
            trades.update(self.broker.getTrades(brokerId))
        
        if alpha in self.tradeBook:
            self.tradeBook[alpha]["state"] = "CLOSED"
            self.tradeBook[alpha]["currentUnits"] = 0
            self.tradeBook[alpha]["marginUsed"] = 0
            self.tradeBook[alpha]["orderFee"] += orderEvent.OrderFee.Value.Amount
            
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
                for brokerId in order.BrokerId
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
                # TODO #31 create logic in updateTradeQC for a situation when position is flipped LONG/SHORT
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
if __name__ == "__main__":
    tradeBook = TradeBook(1, oandaTocken)
    tradeBook.openTradeBookQC()
    print(json.dumps(tradeBook.broker.getOpenTrades(), indent=2))
    # tradeBook.writeOpenTradesFile()