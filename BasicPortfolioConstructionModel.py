from AlgorithmImports import *
import numpy as np
import Config
from tradeBook import Trade, TradeBook


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algo, tradeBook):
        self.algo = algo
        self.ordersManager = OrdersManager(self.algo)
        self.tradeBook: TradeBook = tradeBook

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algo.Portfolio.TotalPortfolioValue
        trades = []
        for insight in insights:
            alpha = insight.SourceModel
            symbol = insight.Symbol

            self.tradeBook.cleanBook()

            # check if invested and reversed trade, and append to trades to kill first
            if self.isReverseTrade(symbol, insight.Direction):
                self.algo.Debug(f"Reverse Trade Logic for {alpha}-{symbol}")
                for k in self.tradeBook.book.keys():
                    tradeToKill = self.tradeBook.getTrade(k)
                    if symbol == tradeToKill.symbol:
                        tradeToKill.direction = InsightDirection.Flat
                        tradeToKill.quantity *= -1
                        trades.append(tradeToKill)

                tradesQty = sum([-1 * t.quantity for t in trades])
                self.algo.Debug(
                    f"Will kill that amount {tradesQty} holding {self.algo.Portfolio[symbol].Quantity}"
                )
                # if untracked positions are in the market, kill them too
                if self.algo.Portfolio[symbol].Quantity != tradesQty:
                    self.algo.Debug(
                        f"Quantity of {symbol} doesnt match trades to kill quantity"
                    )
                    self.algo.Debug("Create an order to close the rest")
                    self.tradeBook.addTrade(symbol, "KillTheRest")
                    tradeToKill = self.tradeBook.getTrade("KillTheRest")
                    tradeToKill.direction = InsightDirection.Flat
                    tradeToKill.quantity = (
                        tradesQty - self.algo.Portfolio[symbol].Quantity
                    )
                    trades.append(tradeToKill)

            # Creating new trade
            if alpha not in self.tradeBook.book.keys():
                self.tradeBook.addTrade(symbol, alpha)

            # preventing same alpha firing twice
            elif self.sameDirection(alpha, insight.Direction):
                return []

            trade = self.tradeBook.getTrade(alpha)

            trade.stop = Config.STOP_LOSSES[alpha]
            trade.stop *= Config.VOLATILITY_MULTIPLIER

            monthlyWeight = Config.MONTHLY_WEIGHTS[self.algo.Time.month - 1] / 100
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
                # self.calcStopLoss(trade)

            # self.algorithm.Debug(f"{alpha}:{str(insight.Symbol)}: ORDER SIZE: {qty}, ACCOUNT SIZE: {tpv}")
            trades.append(trade)
            self.ordersManager.processTrades(trades)

        return []

    def calcStopLoss(self, trade):
        close = self.algo.Securities[trade.symbol].Close
        trade.stopLoss = close + np.sign(-1 * trade.quantity) * trade.stop

    def getDirection(self, direction):
        if direction > 0:
            return InsightDirection.Up
        elif direction < 0:
            return InsightDirection.Down
        else:
            return InsightDirection.Flat

    def isReverseTrade(self, symbol, direction):
        security = self.algo.Portfolio[symbol]
        isOpposite = np.sign(security.Quantity) != direction
        isNotExitOrder = direction != InsightDirection.Flat
        return isOpposite and security.Invested and isNotExitOrder

    def sameDirection(self, alpha, direction):
        return self.tradeBook.book[alpha].direction == direction

    def quantityRoundingRule(self, qty, symbol):
        if symbol in [
            self.algo.DE30EUR,
            self.algo.SPX500USD,
            self.algo.US30USD,
        ]:
            return round(qty, self.algo.symbolRounding[symbol])
        else:
            return 0 if qty < 0.6 else 1 if 0.6 <= qty < 1 else int(qty)


class OrdersManager:
    def __init__(self, algo):
        self.algo = algo

    def processTrades(self, trades):
        for trade in trades:
            if trade.direction == InsightDirection.Flat:
                self.closeTrade(trade)
            else:
                self.openTrade(trade)

    def openTrade(self, trade: Trade):
        trade.entryTicket = self.algo.MarketOrder(
            trade.symbol, trade.quantity, False, f"#Entry#{trade.alpha}"
        )
        self.algo.Debug(f"ENTRYORDER {trade.entryTicket.ToString()}")

        # if trade.entryTicket.Status == OrderStatus.Filled:
        #     trade.stopLoss = self.calcStopPrice(
        #         trade.entryTicket, trade.quantity, trade.stop, trade.symbol
        #     )
        #     trade.stopTicket = self.algorithm.StopMarketOrder(
        #         trade.symbol,
        #         -1 * trade.quantity,
        #         stopPrice,
        #         f"#StoppedOut#{trade.alpha}",
        #     )
        #     self.algorithm.Debug(f"STOPORDER {trade.stopTicket.ToString()}")

    def calcStopPrice(self, marketTicket, qty, stop, symbol):
        stopPrice = marketTicket.AverageFillPrice + np.sign(-1 * qty) * stop
        try:
            n = len(str(self.algo.Securities[symbol].Close).split(".")[1])
        except (IndexError):
            n = 0
        stopPrice = round(stopPrice, n)
        return stopPrice

    def closeTrade(self, trade: Trade):
        self.algo.MarketOrder(
            trade.symbol, trade.quantity, False, f"#Liquidated#{trade.alpha}"
        )
