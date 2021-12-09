from QCImports import *
import numpy as np


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm, positionRisk):
        self.algorithm = algorithm
        self.positionRisk = positionRisk
        self.ordersManager = OrdersManager(self.algorithm)
        self.tradeBook = self.__initTradeBook()

    def __initTradeBook(self):
        tradeBook = {}
        for alpha in self.algorithm.alphas:
            tradeBook[alpha] = 0
        return tradeBook

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        for insight in insights:

            stop = self.algorithm.stopLosses[insight.SourceModel]
            qty = (self.positionRisk * tpv) / stop
            qty = self.quantityRoundingRule(qty, insight.Symbol)

            quantity = 0
            if insight.Direction == InsightDirection.Up:
                quantity = qty
                self.tradeBook[insight.SourceModel] = quantity

            elif insight.Direction == InsightDirection.Down:
                quantity = -1 * qty
                self.tradeBook[insight.SourceModel] = quantity

            elif insight.Direction == InsightDirection.Flat:
                if self.algorithm.LiquidationMode == "FULL":
                    quantity = 0

                elif self.algorithm.LiquidationMode == "PART":
                    quantity = -1 * self.tradeBook[insight.SourceModel]

                self.tradeBook[insight.SourceModel] = 0

            # self.algorithm.Debug(f"{insight.SourceModel}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")

            target = Target(
                insight.Symbol, quantity, insight.SourceModel, stop, insight.Direction
            )
            self.ordersManager.placeMarketsAndStops(target)

        return []

    def quantityRoundingRule(self, qty, symbol):
        if symbol in [
            self.algorithm.DE30EUR,
            self.algorithm.SPX500USD,
            self.algorithm.US30USD,
        ]:
            return round(qty, self.algorithm.symbolRounding[symbol])
        else:
            return 0 if qty < 0.6 else 1 if 0.6 <= qty < 1 else int(qty)


class Target:
    def __init__(self, symbol, quantity, alpha, stop, direction):
        self.symbol = symbol
        self.quantity = quantity
        self.alpha = alpha
        self.stop = stop
        self.direction = direction


class OrdersManager:
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def placeMarketsAndStops(self, target):

        if (
            self.algorithm.LiquidationMode == "FULL"
            and target.direction == InsightDirection.Flat
        ):
            self.algorithm.Liquidate(target.symbol, f"#Liquidated#{target.alpha}")
        elif (
            self.algorithm.LiquidationMode == "PART"
            and target.direction == InsightDirection.Flat
        ):
            self.algorithm.MarketOrder(
                target.symbol, target.quantity, False, f"#Liquidated#{target.alpha}"
            )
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
