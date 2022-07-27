from AlgorithmImports import *
import numpy as np
import Config


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm):
        self.algorithm = algorithm
        self.ordersManager = OrdersManager(self.algorithm)

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        trades = []
        for insight in insights:
            sl = Config.STOP_LOSSES[insight.SourceModel]
            vol = self.algorithm.VOLATILITY_MULTIPLIER
            trade = Trade(
                alpha=insight.SourceModel,
                symbol=insight.Symbol,
                stop=sl * vol,
                direction=insight.Direction,
            )

            monthlyWeight = Config.monthlyWeights[self.algorithm.Time.month - 1] / 100
            alphaWeight = insight.Confidence / 100

            positionRisk = (monthlyWeight + alphaWeight) / 2

            qty = (positionRisk * tpv) / trade.stop
            qty = self.quantityRoundingRule(qty, trade.symbol)

            if trade.direction == InsightDirection.Flat:
                trade.quantity = 0
            else:
                trade.quantity = trade.direction * qty

            # self.algorithm.Debug(f"{insight.SourceModel}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")

            trades.append(trade)
            self.ordersManager.processTrades(trades)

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


class Trade:
    alpha = ...
    symbol = ...
    quantity = ...
    stop = ...
    direction = ...


class OrdersManager:
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def processTrades(self, trades):
        for trade in trades:
            if trade.direction == InsightDirection.Flat:
                self.closeTrade(trade)
            else:
                self.openTrade(trade)

    def openTrade(self, trade: Trade):
        ticket = self.algorithm.MarketOrder(
            trade.symbol, trade.quantity, False, f"#Entry#{trade.alpha}"
        )
        self.algorithm.Debug(f"ENTRYORDER {ticket.ToString()}")

        if ticket.Status == OrderStatus.Filled:
            stopPrice = self.calcStopPrice(ticket, trade)
            stopTicket = self.algorithm.StopMarketOrder(
                trade.symbol,
                -1 * trade.quantity,
                stopPrice,
                f"#StoppedOut#{trade.alpha}",
            )
            self.algorithm.Debug(f"STOPORDER {stopTicket.ToString()}")

    def calcStopPrice(self, ticket, trade):
        qty, stop, symbol = (trade.quantity, trade.stop, trade.symbol)
        stopPrice = ticket.AverageFillPrice + np.sign(-1 * qty) * stop
        try:
            n = len(str(self.algorithm.Securities[symbol].Close).split(".")[1])
        except (IndexError):
            n = 0
        stopPrice = round(stopPrice, n)
        return stopPrice

    def closeTrade(self, trade: Trade):
        self.algorithm.MarketOrder(
            trade.symbol, trade.quantity, False, f"#Liquidated#{trade.alpha}"
        )
        # if trade.stopTicket is not None:
        #     trade.stopTicket.Cancel()
        # else:
        #     # self.algorithm.Transactions.CancelOpenOrders(trade.symbol)
        #     pass
