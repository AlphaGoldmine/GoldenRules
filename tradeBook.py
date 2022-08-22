from AlgorithmImports import *
from typing import Dict
import numpy as np
import api


class Trade:
    def __init__(
        self,
        symbol,
        alpha,
        action="",
        quantity: float = 0,
        stop=None,
        direction=None,
        stopLoss=None,
    ) -> None:
        self.symbol: Symbol = symbol
        self.alpha = alpha
        self.action = action
        self.quantity = quantity
        self.stop = stop
        self.direction = direction
        self.stopLoss = stopLoss

    @property
    def isOpen(self) -> bool:
        return api.tradeExists(self.alpha)

    def __str__(self):
        return f"{self.alpha} is holding {self.quantity} units of {self.symbol}"


def getOpenTrades(algo):
    trades = api.getAllOpenTrades().json()
    res = {}
    if trades:
        for t in trades:
            trade = Trade(
                symbol=algo.alphaSymbolMap[t["alpha"]],
                alpha=t["alpha"],
                quantity=t["quantity"],
                direction=getDirection(np.sign(-1 * t["quantity"])),
                stopLoss=t["stopLoss"],
            )
            res[trade.alpha] = trade
    return res


def getDirection(direction):
    return (
        InsightDirection.Up
        if direction > 0
        else InsightDirection.Down
        if direction < 0
        else InsightDirection.Flat
    )


# class TradeBook:
#     def __init__(self, algorithm) -> None:
#         self.book: Dict[str, Trade] = {}
#         self.algorithm = algorithm

#     def addTrade(self, symbol, alpha):
#         self.book[alpha] = Trade(symbol, alpha)

#     def getTrade(self, alpha) -> Trade:
#         return self.book[alpha]

#     def closeTrade(self, alpha):
#         api.closeTrade(alpha)
#         if alpha in self.book.keys():
#             self.book.pop(alpha)

#     def cleanBook(self):
#         for alpha in self.book.keys():
#             if not api.tradeExists(alpha):
#                 self.book.pop(alpha)

#     def openTrade(self, alpha):
#         api.openTrade(self.book[alpha])

#     def load(self) -> bool:
#         trades = api.getAllOpenTrades().json()
#         if trades:
#             self.algorithm.Debug(trades)
#             for t in trades:
#                 trade = Trade(
#                     symbol=self.algorithm.alphaSymbolMap[t["alpha"]],
#                     alpha=t["alpha"],
#                     quantity=t["quantity"],
#                     direction=self.getDirection(np.sign(-1 * t["quantity"])),
#                     stopLoss=t["stopLoss"],
#                 )
#                 self.book[t["alpha"]] = trade
#             return True
#         else:
#             return False

#     def getDirection(self, direction):
#         return (
#             InsightDirection.Up
#             if direction > 0
#             else InsightDirection.Down
#             if direction < 0
#             else InsightDirection.Flat
#         )

#     def __str__(self):
#         compStr = ""
#         if self.book:
#             compStr = "\n==============TRADES IN THE BOOK===================\n"
#             for k in self.book.keys():
#                 compStr += f"{self.book[k]}\n"
#             compStr += "==================================================="
#         else:
#             compStr = "TradeBook is empty"
#         return compStr
