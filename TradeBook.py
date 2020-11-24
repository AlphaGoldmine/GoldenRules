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
    
    def getAccountId(self):
        header = {
            "Authorization": self.__token,
            'Content-Type': 'application/json',
        }
        return requests.get(self.url, headers=header).json()["accounts"][0]["id"]

    def getOpenTrades(self):
        header = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        url = f"{self.url}/{self.__accId}/openTrades"
        return requests.get(url, headers=header).json()["trades"]
    
    def getTrade(self, brokerId):
        header = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return requests.get(url, headers=header).json()["trades"]
    
    def getClosedTrades(self, brokerId) -> list:
        header = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        url = f"{self.url}/{self.__accId}/transactions/{brokerId}"
        return requests.get(url, headers=header).json()["transaction"]["tradesClosed"]


class TradeBook:
    file = "TradeBook.json"
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.broker = OandaBroker(token)
        self.book = {}

    def openTradeBookQC(self):
        tradesBroker = self.broker.getOpenTrades()
        tradesDB = self.getOpenTradesDB()

        matched = []
        unmatched = []
        
        closed = ['439', '432', '425', '418', '409']

        # self.writeOpenTradesFile(trades)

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
    
    def updateTradeQC(self):
        # TODO #25
        pass

    def openTradeBook(self, alpha, order, orderEvent):
        self.book[alpha] = {
            "symbol": order.Symbol,
            "alpha": alpha,
            "curQuantity": order.Quantity,
            "state": "OPEN",
            "oTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None),
            "oPrice": orderEvent.FillPrice,
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "iniQuantity": order.Quantity,
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderFee": orderEvent.OrderFee.Value.Amount,
            "currency": order.PriceCurrency,
            "oOrderId": order.Id,
            "oBrokerId": Utility.asArray(order.BrokerId),
            "unrealizedPL": 0,
            "marginUsed": 0,
            "financing": 0,
            "realizedPL": 0,
            "cTime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None),
            "cPrice": orderEvent.FillPrice,
            "cOrderId": order.Id,
            "cBrokerId": Utility.asArray(order.BrokerId),
        }

    def openTradeQC(self, order, orderEvent):
        alpha = Utility.splitTag(order.Tag)[1]
        if alpha not in self.book:
            self.openTradeBook(alpha, order, orderEvent)
        else:
            self.updateTradeQC()

        for brokerId in order.BrokerId:
            trade = self.broker.getTrade(brokerId)
            self.book[alpha]["marginUsed"] += int(trade["marginUsed"])

        TradingActivityLogger.pushUpdateTrade(self.algorithm, self.book[alpha])
        
    def closeTradeQC(self, order, orderEvent):
        alpha = Utility.splitTag(order.Tag)[1]
        if alpha in self.book:
            self.book[alpha]["state"] = "CLOSED"
            self.book[alpha]["curQuantity"] = 0
            self.book[alpha]["orderFee"] += orderEvent.OrderFee.Value.Amount
            
            trades = self.broker.getTrade(alpha["oBrokerId"])
            for trade in trades:
                self.book[alpha]["realizedPL"] += float(trade["realizedPL"])
                self.book[alpha]["financing"] += float(trade["financing"])
                self.book[alpha]["unrealizedPL"] += float(trade["unrealizedPL"])
            
            TradingActivityLogger.pushUpdateTrade(self.algorithm, order, orderEvent, self.book[alpha])
            
            self.book.pop(alpha)
        else:
            # check if db dont have this open position
            openTrades = pd.DataFrame(json.loads(self.getOpenTradesDB())["rows"])
            if alpha in list(openTrades["alpha"]):
                # if yes, use broker ids to take data from closed trades
                for brokerId in order.BrokerId
                    closedTrades = self.broker.getClosedTrades(brokerId)
                    #TODO #27
                    # push closed trade - new trade essentially
            else:
                self.book.pop(alpha)

if __name__ == "__main__":
    tradeBook = TradeBook(1, oandaTocken)
    tradeBook.openTradeBookQC()
    print(json.dumps(tradeBook.broker.getOpenTrades(), indent=2))
    # tradeBook.writeOpenTradesFile()