import requests
import json
import os
from apiSecrets import oandaTocken
from LoggingFramework import TradingActivityLogger, Config, Utility

class TradeBook:
    url = "https://api-fxpractice.oanda.com/v3/accounts"
    file = "TradeBook.json"
    def __init__(self, algorithm, token):
        self.algorithm = algorithm
        self.__token = token
        self.__accId = self.getAccountId()
        self.book = {}

    def openTradeBookQC(self):
        tradesBroker = self.getOpenTradesBroker()
        
        #TODO #23
        tradesFile = self.getOpenTradesFile()
        
        tradesDB = self.getOpenTradesDB()

        trades = [i["id"] for i in tradesBroker]
        
        matched = []
        unmatched = []
        
        closed = ['439', '432', '425', '418', '409']

        # self.writeOpenTradesFile(trades)

    def getAccountId(self):
        header = {
            "Authorization": self.__token,
            'Content-Type': 'application/json',
        }
        return requests.get(self.url, headers=header).json()["accounts"][0]["id"]

    def getOpenTradesBroker(self):
        header = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        url = f"{self.url}/{self.__accId}/openTrades"
        return requests.get(url, headers=header).json()["trades"]
    
    def getOpenTradeBroker(self, brokerId):
        header = {
            "Authorization": self.__token,
            "accountID": self.__accId,
            "Accept-Datetime-Format": "RFC3339",
        }
        url = f"{self.url}/{self.__accId}/trades/{brokerId}"
        return requests.get(url, headers=header).json()["trades"]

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
        return dict


        

    def openTradeQC(self, order, orderEvent):
        tags = Config.spiltHash.findall(order.Tag)
        if len(tags) < 2:
            tags = [order.Tag, f"ALPHA - {str(order.Symbol)}"]
        alpha = tags[1]

        if alpha not in self.book:
            self.book[alpha] = {
                "symbol": order.Symbol,
                "alpha": alpha,
                "curQuantity": order.Quantity,
                "state": "OPEN",
                "oOrderId": order.Id,
                "oBrokerId": order.BrokerId,
                "orderFee": orderEvent.OrderFee.Value.Amount,
                "unrealizedPL": 0,
                "marginUsed": 0,
            }
        
        for brokerId in order.BrokerId:
            trade = self.getOpenTradeBroker(brokerId)
            self.book[alpha]["marginUsed"] += int(trade["marginUsed"])

        TradingActivityLogger.pushOpenTrade(self.algorithm, order, orderEvent, self.book[alpha])
        #TODO #23
        
    def closeTradeQC(self, order, orderEvent):
        tags = Config.spiltHash.findall(order.Tag)
        if len(tags) < 2:
            tags = [order.Tag, f"ALPHA - {str(order.Symbol)}"]
        alpha = tags[1]
        if alpha in self.book:
            self.book[alpha] = {
                "symbol": order.Symbol,
                "alpha": alpha,
                "state": "IMPLEMENT",
                "curQuantity": "IMPLEMENT",
                "orderFee": orderEvent.OrderFee.Value.Amount, "IMPLEMENT"
                "cOrderId": order.Id,
                "cBrokerId": order.BrokerId,
                "realizedPL": "IMPLEMENT",
                "financing": "IMPLEMENT",
                "unrealizedPL": "IMPLEMENT",
                "marginUsed": "IMPLEMENT",
            }
            TradingActivityLogger.pushUpdateTrade(self.algorithm, order, orderEvent, self.book[alpha])
        else:
            # check if everything is updated
            pass
        
        # closing the trade in the book
        self.book.pop(alpha)

        
        #TODO #23

if __name__ == "__main__":
    tradeBook = TradeBook(1, oandaTocken)
    tradeBook.openTradeBookQC()
    print(json.dumps(tradeBook.getOpenTradesBroker(), indent=2))
    # tradeBook.writeOpenTradesFile()