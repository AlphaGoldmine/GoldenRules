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
        trades = requests.get(f"{self.url}/{self.__accId}/openTrades", headers=header).json()["trades"]
        return trades

    def getOpenTradesFile(self):
        if os.path.isfile(self.file):
            with open(self.file, "r") as f:
                return json.load(f)
    
    def writeOpenTradesFile(self, ids=0):
        trades = {
            "FridayGoldRush": ids,
            "TurnaroundTuesday": [555555555],
        }
        with open(self.file, 'w') as file:
            json.dump(trades, file)

    def getOpenTradesDB(self):
        return dict

    def openTradeBookQC(self):
        tradesBroker = self.getOpenTradesBroker()
        tradesFile = self.getOpenTradesFile()
        tradesDB = self.getOpenTradesDB()

        trades = [i["id"] for i in tradesBroker]
        
        matched = []
        unmatched = []
        
        closed = ['439', '432', '425', '418', '409']

        # self.writeOpenTradesFile(trades)
        

    def openTrade(self, order, orderEvent):
        alpha = Config.spiltHash.findall(order.Tag)[1]
        self.book[alpha] = {
            "symbol": str(order.Symbol),
            "alpha": alpha,
            "state": "OPEN",
            "openTime": str(order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)),
            "openPrice": str(orderEvent.FillPrice),
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "iniQuantity": str(order.Quantity),
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "orderFee": str(orderEvent.OrderFee.Value.Amount),
            "currency": order.PriceCurrency,
            "oOrderId": str(order.Id),
            "oBrokerId": Utility.asArray(order.BrokerId),
        }
        TradingActivityLogger.pushTrade(self.algorithm, order, orderEvent, self.book)
        
    def closeTrade(self, order, orderEvent):
        alpha = Config.spiltHash.findall(order.Tag)[1]
        trade = {
            "symbol": str(order.Symbol),
            "alpha": alpha,
            "state": "IMPLEMENT",
            "closeTime": str(order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)),
            "closePrice": str(orderEvent.FillPrice),
            "curQuantity": "IMPLEMENT",
            "orderFee": str(orderEvent.OrderFee.Value.Amount), "IMPLEMENT"
            "cOrderId": str(order.Id),
            "cBrokerId": Utility.asArray(order.BrokerId),
            "realizedPL": "IMPLEMENT",
            "financing": "IMPLEMENT",
            "unrealizedPL": "IMPLEMENT",
            "marginUsed": "IMPLEMENT",
        }

if __name__ == "__main__":
    tradeBook = TradeBook(1, oandaTocken)
    tradeBook.openTradeBookQC()
    print(json.dumps(tradeBook.getOpenTradesBroker(), indent=2))
    # tradeBook.writeOpenTradesFile()