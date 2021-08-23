from QCImports import *
from LoggingFramework import TradingActivityLogger
import numpy as np
from TradeBook import TradeBook


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm, positionRisk, tradeBook: TradeBook):
        self.algorithm = algorithm
        self.positionRisk = positionRisk
        self.ordersManager = OrdersManager(self.algorithm)
        self.tradeBook = tradeBook

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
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

            stop = self.algorithm.stopLosses[insight.SourceModel]
            qty = (self.positionRisk * tpv) / stop
            qty = 0 if qty < 0.6 else 1 if 0.6 <= qty < 1 else int(qty)
            # self.algorithm.Debug(f"{insight.SourceModel}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")
            target = Target(insight.Symbol, qty * direction, insight.SourceModel, stop)
            self.ordersManager.placeMarketsAndStops(target)

        return []


class Target:
    def __init__(self, symbol, quantity, alpha, stop):
        self.symbol = symbol
        self.quantity = quantity
        self.alpha = alpha
        self.stop = stop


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
