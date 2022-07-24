from QCImports import *
import Config
from typing import Dict


class Trade:
    def __init__(
        self,
        symbol,
        alpha,
        quantity=0,
        stop=None,
        direction=None,
        entryTicket=None,
        stopTicket=None,
        brokerId=None,
    ) -> None:
        self.symbol: Symbol = symbol
        self.alpha = alpha
        self.quantity = quantity
        self.stop = stop
        self.direction = direction
        self.entryTicket: OrderTicket = entryTicket
        self.stopTicket: OrderTicket = stopTicket
        self.brokerId = brokerId

    @property
    def isOpen(self) -> bool:
        return Config.isTraded(self.alpha)

    def symbolToString(self):
        self.symbol = self.symbol.ToString()
    
    def __str__(self):
        return f"{self.alpha} is holding {self.quantity} units of {self.symbol}"


class TradeBook:
    def __init__(self, algorithm) -> None:
        self.book: Dict[str, Trade] = {}
        self.algorithm = algorithm

    def addTrade(self, symbol, alpha):
        self.book[alpha] = Trade(symbol, alpha)
        try:
            Config.addTrade(alpha)
        except Exception as e:
            self.algorithm.Debug(e)

    # def addTrade(self, alpha, trade):
    #     self.book[alpha] = trade

    def updateBook(self, trade: Trade):
        self.book[trade.alpha] = trade

    def getTrade(self, alpha) -> Trade:
        return self.book[alpha]

    def dropTrade(self, alpha):
        Config.clearTrade(alpha)
        if self.tradeExists(alpha):
            self.book.pop(alpha)

    def tradeExists(self, alpha):
        return alpha in self.book.keys()
    
    def cleanBook(self):
        alphasToClean = []
        for alpha in self.book.keys():
            if not Config.isTraded(alpha):
                alphasToClean.append(alpha)

        if alphasToClean:
            for a in alphasToClean:
                self.dropTrade(a)
                self.algorithm.Debug(
                    f"{a} cleared from the book due to manual intervention"
                )

    def dump(self):
        pass

    def load(self):
        pass

    def __str__(self):
        compStr = ""
        if self.book:
            compStr = "==============TRADES IN THE BOOK===================\n"
            for k in self.book.keys():
                compStr += f"{self.book[k]}\n"
            compStr += "==================================================="
        else:
            compStr = "TradeBook is empty"
        return compStr
