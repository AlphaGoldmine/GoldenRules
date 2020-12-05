from datetime import datetime
from QuantConnect import Algorithm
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
    def __init__(self, algorithm, token) -> None:
        self.algorithm = algorithm
        self.broker = OandaBroker(token)
        self.book = {}
    
    def syncDB(self):
        """Synchronizing DB with the tradebook
        """
        openTrades = self.getOpenTradesDB()
        if not openTrades:
            self.algorithm.Debug("No open Trades in DB")
            return
        
        for o in openTrades:
            
            self.tradeBook[o["alpha"]] = {k:v for k,v in o.items() if k != "userid"}


            for i in o["oBrokerId"]:
                pass










    def getOpenTradesDB(self):
        headers = {
            "apiKey": apiKey,
            "Content-Type": "json"
        }
        return requests.get(Config.getTradebookUrl, headers=headers).json()
