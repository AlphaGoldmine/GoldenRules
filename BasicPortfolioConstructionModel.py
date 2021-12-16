from typing import List
from QCImports import *
import numpy as np
import Config
from tradeBook import Trade, TradeBook
import pytz


class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm, tradeBook):
        self.algorithm = algorithm
        self.ordersManager = OrdersManager(self.algorithm)
        self.tradeBook: TradeBook = tradeBook

    def CreateTargets(self, algorithm: QCAlgorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        self.tradeBook.load()
        trades = []
        for insight in insights:
            alpha = insight.SourceModel
            symbol = insight.Symbol

            if not self.tradeBook.tradeExists(alpha):
                # self.matchBookAndBrokerAccount(alpha)
                self.tradeBook.addTrade(symbol, alpha)

            # check if invested and reversed trade, and append to trades to kill first
            if self.isReverseTrade(symbol, insight.Direction):
                self.algorithm.Debug(f"Reverse Trade Logic for {alpha}-{symbol}")
                for k in self.tradeBook.book.keys():
                    tradeToKill = self.tradeBook.getTrade(k)
                    if symbol == tradeToKill.symbol:
                        tradeToKill.direction = InsightDirection.Flat
                        tradeToKill.quantity *= -1
                        trades.append(tradeToKill)

            trade = self.tradeBook.getTrade(alpha)

            trade.stop = Config.STOP_LOSSES[alpha]
            qty = (Config.POSITION_RISK * tpv) / trade.stop
            qty = self.quantityRoundingRule(qty, symbol)

            # Close the trade
            if insight.Direction == InsightDirection.Flat:
                trade.direction = InsightDirection.Flat

                if self.algorithm.LiquidationMode == "FULL":
                    trade.quantity = 0

                elif self.algorithm.LiquidationMode == "PART":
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
                if trade == InsightDirection.Flat:
                    self.tradeBook.dropTrade(trade.alpha)

            # save tradeBook
            self.tradeBook.dump()

        return []

    # def matchBookAndBrokerAccount(self, alpha):
    #     invested = [x.Symbol for x in self.algorithm.Portfolio.Values if x.Invested]
    #     # tickets = [self.algorithm.Transactions.GetOpenOrderTickets(s) for s in invested]

    #     # openOrders = [
    #     #     self.algorithm.Transactions.GetOpenOrders(o) for oo in invested for o in oo
    #     # ]
    #     accountTrades = {}

    #     for symbol in invested:
    #         openOrders = self.algorithm.Transactions.GetOpenOrders(symbol)
    #         for order in openOrders:
    #             orderTime = (
    #                 order.Time.astimezone(Config.NY_TZ)
    #                 .replace(tzinfo=None)
    #                 .replace(microsecond=0)
    #             )
    #             self.algorithm.Debug(f"{orderTime}: {order.ToString()}")
    #             for alpha in self.algorithm.AlphaTradingCalendar.AlphaInstances.keys():
    #                 instance = self.algorithm.AlphaTradingCalendar.AlphaInstances[alpha]

    #                 planed = [to for _, to in instance.holdFromTo]
    #                 if orderTime not in planed:
    #                     # self.algorithm.Debug(f"{alpha} planed: {planed}")
    #                     continue

    #                 self.algorithm.Debug(
    #                     f"HURRRAAA Alpha found {alpha}: {order.ToString()}"
    #                 )

    #                 tradeDir = -1 * np.sign(order.Quantity)
    #                 d = self.getDirection(tradeDir)
    #                 ticket = self.algorithm.Transactions.GetOrderTicket(order.Id)
    #                 accountTrades[alpha] = Trade(
    #                     order.Symbol, alpha, -1 * order.Quantity, None, d, None, ticket,
    #                 )
    #                 break

    #     self.algorithm.Debug(accountTrades)

    # Match with book

    # for order in openOrders:
    #     if order.Symbol not in invested:
    #         continue

    #     if order.OrderType == OrderType.StopMarket:
    #         self.algorithm.Debug(f"Stop Found {order.ToString()}")
    #     else:
    #         self.algorithm.Debug(f"Something Else: {order.ToString()}")

    #     _, alpha = Config.splitTag(order.Tag)
    #     tradeDir = -1 * np.sign(order.Quantity)
    #     direction = self.getDirection(tradeDir)
    #     ticket = self.algorithm.Transactions.GetOrderTicket(order.Id)
    #     accountTrades[alpha] = Trade(
    #         order.Symbol, alpha, -1 * order.Quantity, None, direction, None, ticket
    #     )

    # TODO matching orders without tag to execution time with trading calender

    def getDirection(self, direction):
        return (
            InsightDirection.Up
            if direction > 0
            else InsightDirection.Down
            if direction < 0
            else InsightDirection.Flat
        )

    def isReverseTrade(self, symbol, direction):
        security = self.algorithm.Portfolio[symbol]
        isOpposite = np.sign(security.Quantity) != direction
        isInvested = security.Invested == True
        isNotExitOrder = direction != InsightDirection.Flat
        return isOpposite and isInvested and isNotExitOrder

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
            self.algorithm.Debug(f"CLOSING Trade initiated: {trade}")
            self.closeTrade(trade)
            trade.clearTrade()
        else:
            self.algorithm.Debug(f"OPENING Trade initiated: {trade}")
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

    def liquidateAll(self, symbol, alpha):
        self.algorithm.Liquidate(symbol, f"#Liquidated#{alpha}")
        Config.clearTrade(self.alpha)

    def calcStopPrice(self, marketTicket, qty, stop, symbol):
        stopPrice = marketTicket.AverageFillPrice + np.sign(-1 * qty) * stop
        try:
            n = len(str(self.algorithm.Securities[symbol].Close).split(".")[1])
        except (IndexError):
            n = 0
        stopPrice = round(stopPrice, n)
        return stopPrice

    def closeTrade(self, trade: Trade):
        if self.algorithm.LiquidationMode == "FULL":
            self.algorithm.Liquidate(trade.symbol, f"#Liquidated#{trade.alpha}")
        if self.algorithm.LiquidationMode == "PART":
            self.algorithm.MarketOrder(
                trade.symbol, trade.quantity, False, f"#PartiallyOut#{trade.alpha}"
            )
            if trade.stopTicket is not None:
                trade.stopTicket.Cancel()
            else:
                # self.algorithm.Transactions.CancelOpenOrders(trade.symbol)
                pass
