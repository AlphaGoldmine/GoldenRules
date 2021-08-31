from QCImports import *
import QuantConnect
import typing

from LoggingFramework import TradingActivityLogger
import numpy as np
from TradeBook import TradeBook


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, positionRisk, stopLosses, tradeBook: TradeBook):
        self.positionRisk = positionRisk
        self.stopLosses = stopLosses
        self.tradeBook = tradeBook

    def CreateTargets(
        self, algorithm: QCAlgorithm, insights: typing.List[Insight]
    ) -> System.Collections.Generic.IEnumerable[IPortfolioTarget]:

        tpv = algorithm.Portfolio.TotalPortfolioValue
        targets = []
        for insight in insights:

            direction = (
                1
                if insight.Direction == InsightDirection.Up
                else -1
                if insight.Direction == InsightDirection.Down
                else 0
            )

            # # last check to prevent order flooding - VERY IMPORTANT
            # if floodPrevented(insight.SourceModel, self.tradeBook.book, direction):
            #     continue

            TradingActivityLogger.pushInsights(insight, direction)

            stop = self.stopLosses[insight.SourceModel]
            qty = (self.positionRisk * tpv) / stop
            qty = 0 if qty < 0.6 else 1 if 0.6 <= qty < 1 else int(qty)
            # self.algorithm.Debug(f"{insight.SourceModel}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")

            qtyPortfolioAdj = algorithm.Portfolio[insight.Symbol].Quantity
            if np.sign(qtyPortfolioAdj) != direction:
                qtyPortfolioAdj = 0

            targetQty = qty * direction + qtyPortfolioAdj

            targets.append(Target(insight.Symbol, targetQty, insight.SourceModel, stop))

        return targets


class Target(
    System.Object, QuantConnect.Algorithm.Framework.Portfolio.IPortfolioTarget
):
    def __init__(self, symbol, quantity, alpha, stop) -> None:
        self.symbol = symbol
        self.quantity = quantity
        self.alpha = alpha
        self.stop = stop

    @property
    def Symbol(self) -> QuantConnect.Symbol:
        return self.symbol

    @property
    def Quantity(self) -> float:
        return self.quantity


class OrdersManager:
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def placeMarketsAndStops(self, target):

        if target.quantity == 0:
            self.algorithm.Liquidate(target.symbol, f"#Liquidated#{target.alpha}")
        else:
            marketTicket = self.algorithm.MarketOrder(
                target.symbol, target.quantity, False, f"#Entry#{target.alpha}"
            )
            self.algorithm.Debug(f"ENTRYORDER {marketTicket.ToString()}")

            if marketTicket.Status == OrderStatus.Filled:
                stopPrice = (
                    marketTicket.AverageFillPrice
                    + np.sign(-1 * target.quantity) * target.stop
                )

                try:
                    n = len(
                        str(self.algorithm.Securities[target.symbol].Close).split(".")[
                            1
                        ]
                    )
                except (IndexError):
                    n = 0
                stopPrice = round(stopPrice, n)
                stopMarket = self.algorithm.StopMarketOrder(
                    target.symbol,
                    int(-1 * target.quantity),
                    stopPrice,
                    f"#StoppedOut#{target.alpha}",
                )
                self.algorithm.Debug(f"STOPORDER {stopMarket.ToString()}")


def floodPrevented(alpha, book, direction):
    return alpha in book and np.sign(direction) == np.sign(book[alpha]["currentUnits"])
