from QCImports import *
import Config
from typing import Dict

from pathlib import Path
import json
import numpy as np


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

    # def cleanBook(self):
    #     for alpha in self.book.keys():
    #         if self.book[alpha] == InsightDirection.Flat:
    #             self.dropTrade(alpha)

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

    def bookExists(self):
        return Path.is_file(Config.TRADEBOOK_PATH)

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
        self.cleanBook()
        book = {}
        for alpha in self.book.keys():
            trade = self.getTrade(alpha)
            orderId = trade.stopTicket.OrderId
            trade.brokerId = self.algorithm.Transactions.GetOrderById(orderId).BrokerId
            for brokerId in trade.brokerId:
                book[brokerId] = alpha

        with open(Config.TRADEBOOK_PATH, "w") as f:
            json.dump(book, f)

    def load(self) -> bool:
        if not self.bookExists:
            self.algorithm.Debug(f"{Config.TRADEBOOK_PATH} does not exist")
        else:
            with open(Config.TRADEBOOK_PATH, "r") as f:
                jsonLoad = json.load(f)
                self.algorithm.Debug(f"TradeBook loaded: {jsonLoad}")
                self.reconsructBook(jsonLoad)
            return True

    def reconsructBook(self, jsonLoad):
        invested = [x.Symbol for x in self.algorithm.Portfolio.Values if x.Invested]
        openOrders = [
            o for s in invested for o in self.algorithm.Transactions.GetOpenOrders(s)
        ]
        # openOrders = self.getAllOpenOrders(invested)
        self.algorithm.Debug(f"{len(openOrders)} OpenOrders found")
        for order in openOrders:
            for brokerId in order.BrokerId:
                if brokerId not in jsonLoad.keys():
                    self.algorithm.Debug(
                        f"BrokerId: {brokerId} not found. Trade can not be reconstructed."
                    )
                    continue

                alpha = jsonLoad[brokerId]
                tradeDir = -1 * np.sign(order.Quantity)
                trade = Trade(
                    symbol=order.Symbol,
                    alpha=alpha,
                    quantity=-1 * order.Quantity,
                    direction=self.getDirection(tradeDir),
                    stopTicket=self.algorithm.Transactions.GetOrderTicket(order.Id),
                    brokerId=brokerId,
                )
                self.book[alpha] = trade
        self.algorithm.Debug(f"TRADE RECONSTRUCTURED: {self}")

    def getDirection(self, direction):
        return (
            InsightDirection.Up
            if direction > 0
            else InsightDirection.Down
            if direction < 0
            else InsightDirection.Flat
        )

    def __str__(self):
        compStr = ""
        if self.book:
            compStr = "\n==============TRADES IN THE BOOK===================\n"
            for k in self.book.keys():
                compStr += f"{self.book[k]}\n"
            compStr += "==================================================="
        else:
            compStr = "TradeBook is empty"
        return compStr
