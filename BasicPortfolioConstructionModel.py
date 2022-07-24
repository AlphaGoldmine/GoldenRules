from QCImports import *
import numpy as np
import Config
from tradeBook import Trade, TradeBook


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm, tradeBook):
        self.algorithm = algorithm
        self.ordersManager = OrdersManager(self.algorithm)
        self.tradeBook: TradeBook = tradeBook

    def OnSecuritiesChanged(self, algorithm: QCAlgorithm, changes: SecurityChanges):
        self.tradeBook.load()
        self.algorithm.cleanLeftOversIfPresent()
        return super().OnSecuritiesChanged(algorithm, changes)

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        trades = []
        for insight in insights:
            alpha = insight.SourceModel
            symbol = insight.Symbol

            # clean book first in order to avoid confusion
            self.tradeBook.cleanBook()

            # check if invested and reversed trade, and append to trades to kill first
            if self.isReverseTrade(symbol, insight.Direction):
                self.algorithm.Debug(f"Reverse Trade Logic for {alpha}-{symbol}")
                for k in self.tradeBook.book.keys():
                    tradeToKill = self.tradeBook.getTrade(k)
                    if symbol == tradeToKill.symbol:
                        tradeToKill.direction = InsightDirection.Flat
                        tradeToKill.quantity *= -1
                        trades.append(tradeToKill)

                tradesQty = sum([-1 * t.quantity for t in trades])
                self.algorithm.Debug(
                    f"Will kill that amount {tradesQty} holding {self.algorithm.Portfolio[symbol].Quantity}"
                )
                # if untracked positions are in the market, kill them too
                if self.algorithm.Portfolio[symbol].Quantity != tradesQty:
                    self.algorithm.Debug(
                        f"Quantity of {symbol} doesnt match trades to kill quantity"
                    )
                    self.algorithm.Debug("Create an order to close the rest")
                    self.tradeBook.addTrade(symbol, "KillTheRest")
                    tradeToKill = self.tradeBook.getTrade("KillTheRest")
                    tradeToKill.direction = InsightDirection.Flat
                    tradeToKill.quantity = (
                        tradesQty - self.algorithm.Portfolio[symbol].Quantity
                    )
                    trades.append(tradeToKill)

            # Creating new trade
            if not self.tradeBook.tradeExists(alpha):
                self.tradeBook.addTrade(symbol, alpha)

            # preventing same alpha firing twice
            elif self.isExistingTrade(alpha, insight.Direction):
                return []

            trade = self.tradeBook.getTrade(alpha)

            trade.stop = Config.STOP_LOSSES[alpha]
            trade.stop *= Config.VOLATILITY_MULTIPLIER

            monthlyWeight = Config.monthlyWeights[self.algorithm.Time.month - 1] / 100
            alphaWeight = insight.Confidence / 100

            positionRisk = (monthlyWeight + alphaWeight) / 2

            qty = (positionRisk * tpv) / trade.stop
            qty = self.quantityRoundingRule(qty, symbol)

            # Close the trade
            if insight.Direction == InsightDirection.Flat:
                trade.direction = InsightDirection.Flat
                trade.quantity *= -1

            # Open the trade
            else:
                trade.quantity = insight.Direction * qty
                trade.direction = insight.Direction

            # self.algorithm.Debug(f"{alpha}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")
            trades.append(trade)
            self.ordersManager.processTrades(trades)

            # clean trade
            for trade in trades:
                if trade.direction == InsightDirection.Flat:
                    self.tradeBook.dropTrade(trade.alpha)
                    algorithm.Debug(f"Trade dropped: {trade}")

            # save tradeBook
            self.tradeBook.dump()

        return []

    # over the stop order, if present, trade is active, if not, there is no trade book
    # problem hanging stops

    # summing up qty invested and break down to qty in trades.
    # If does not add up, there is smth wrong
    # problem is its complicated and leads to many nuances

    # Trade Flag is False, then no need to close, trade will be dropped from the book
    # problem arises when there is untracked position

    def getDirection(self, direction):
        if direction > 0:
            return InsightDirection.Up
        elif direction < 0:
            return InsightDirection.Down
        else:
            return InsightDirection.Flat

    def isReverseTrade(self, symbol, direction):
        security = self.algorithm.Portfolio[symbol]
        isOpposite = np.sign(security.Quantity) != direction
        isNotExitOrder = direction != InsightDirection.Flat
        return isOpposite and security.Invested and isNotExitOrder

    def isExistingTrade(self, alpha, direction):
        return self.tradeBook.book[alpha].direction == direction

    def quantityRoundingRule(self, qty, symbol):
        if symbol in [
            self.algorithm.DE30EUR,
            self.algorithm.SPX500USD,
            self.algorithm.US30USD,
        ]:
            return round(qty, self.algorithm.symbolRounding[symbol])
        else:
            return 0 if qty < 0.6 else 1 if 0.6 <= qty < 1 else int(qty)


class OrdersManager:
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def processTrades(self, trades):
        for trade in trades:
            self.processTrade(trade)

    def processTrade(self, trade: Trade):
        if trade.direction == InsightDirection.Flat:
            self.closeTrade(trade)
        else:
            self.openTrade(trade)

    def openTrade(self, trade: Trade):
        trade.entryTicket = self.algorithm.MarketOrder(
            trade.symbol, trade.quantity, False, f"#Entry#{trade.alpha}"
        )
        self.algorithm.Debug(f"ENTRYORDER {trade.entryTicket.ToString()}")

        if trade.entryTicket.Status == OrderStatus.Filled:
            stopPrice = self.calcStopPrice(
                trade.entryTicket, trade.quantity, trade.stop, trade.symbol
            )
            trade.stopTicket = self.algorithm.StopMarketOrder(
                trade.symbol,
                -1 * trade.quantity,
                stopPrice,
                f"#StoppedOut#{trade.alpha}",
            )
            self.algorithm.Debug(f"STOPORDER {trade.stopTicket.ToString()}")

    def calcStopPrice(self, marketTicket, qty, stop, symbol):
        stopPrice = marketTicket.AverageFillPrice + np.sign(-1 * qty) * stop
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
        if trade.stopTicket is not None:
            trade.stopTicket.Cancel()
        else:
            # self.algorithm.Transactions.CancelOpenOrders(trade.symbol)
            pass
