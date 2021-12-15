from QCImports import *
import Config
from typing import Dict
import os
import pandas as pd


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
    ) -> None:
        self.symbol = symbol
        self.alpha = alpha
        self.quantity = quantity
        self.stop = stop
        self.direction = direction
        self.entryTicket: OrderTicket = entryTicket
        self.stopTicket: OrderTicket = stopTicket

    @property
    def isOpen(self) -> bool:
        return Config.isTraded(self.alpha)

    def clearTrade(self):
        Config.clearTrade(self.alpha)

    def __str__(self):
        return f"{self.alpha} is holding {self.quantity} units of {self.symbol}"


class TradeBook:
    def __init__(self) -> None:
        self.book: Dict[str, Trade] = {}

    def addTrade(self, symbol, alpha):
        self.book[alpha] = Trade(symbol, alpha)

    # def addTrade(self, alpha, trade):
    #     self.book[alpha] = trade

    def cleanBook(self):
        raise NotImplementedError

    def updateBook(self, trade: Trade):
        self.book[trade.alpha] = trade

    def getTrade(self, alpha) -> Trade:
        return self.book[alpha]

    def dropTrade(self, alpha):
        self.book[alpha].clearTrade()
        self.book.pop(alpha)

    def tradeExists(self, alpha):
        return alpha in self.book.keys()

    def bookExists(self):
        return os.path.isfile(Config.TRADEBOOK_PATH)

    def dump(self):
        df = pd.DataFrame.from_dict(self.book, orient="index")
        df.to_hdf(Config.TRADEBOOK_PATH, "book")

    def load(self):
        if not self.bookExists():
            return
        self.book = pd.DataFrame.to_dict(pd.read_hdf(Config.TRADEBOOK_PATH, "book"))[0]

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
