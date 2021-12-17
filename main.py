from datetime import timedelta
from System import DayOfWeek
from QCImports import *

from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel

import Config

from AlphaTradingCalendar import TradingCalendar
from Alphas import AlphaSettings
from tradeBook import TradeBook

import os
from dateutil.relativedelta import relativedelta as rd
import random


class GoldenRules(QCAlgorithm):
    debugMode = os.getenv("DEBUG")

    def Initialize(self):
        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        # Add Cfds
        self.DE30EUR = self.AddCfd("DE30EUR").Symbol
        self.DE10YBEUR = self.AddCfd("DE10YBEUR").Symbol
        self.SPX500USD = self.AddCfd("SPX500USD").Symbol
        self.US30USD = self.AddCfd("US30USD").Symbol
        self.XAUUSD = self.AddCfd("XAUUSD").Symbol

        # Add Forex
        self.EURUSD = self.AddForex("EURUSD").Symbol

        # Necessary to calculate position sizes through out the algorithm
        self.tradeBook = self.getTradeBook()
        self.tradeBookLoaded = False
        self.alphas = self.getAlphasToUse()
        self.alphaSymbolMap = self.getAlphaSymbolMap()
        self.symbolRounding = self.getSymbolRounding()

        # IMPORTANT --- PART Doesnt Work Yet
        # FULL, PART
        self.LiquidationMode = "FULL"
        self.Debug(f"Set LiquidationMode to: {self.LiquidationMode}")
        # IMPORTANT --- PART Doesnt Work Yet

        self.SetPortfolioConstruction(
            BasicPortfolioConstructionModel(self, self.tradeBook)
        )

        self.SetExecution(ImmediateExecutionModel())

        # SMA with warmUp for TurnaroundTuesday, as the abbriviation TTSMA suggests
        self.TTSMA = Sma(self, self.SPX500USD, 34, Resolution.Daily)

        self.scheduledEvents = {}
        self.AlphaTradingCalendar = None
        self.scheduleAlphaEvents()

        self.Schedule.On(
            "scheduleAlphaEvents",
            self.DateRules.Every(DayOfWeek.Sunday),
            self.TimeRules.At(hour=12, minute=0),
            self.scheduleAlphaEvents,
        )

        # Maintaining HardDisk Flag Database. Just in case, removing leftovers,
        # to avoid useless exit insights
        self.Schedule.On(
            "cleanLeftOversIfPresent",
            self.DateRules.EveryDay(),
            self.TimeRules.At(hour=17, minute=0),
            self.cleanLeftOversIfPresent,
        )

        self.Schedule.On(
            "cancelNakedOrders",
            self.DateRules.EveryDay(),
            self.TimeRules.Every(timedelta(minutes=66)),
            self.cancelNakedOrders,
        )

    def cancelNakedOrders(self):
        pass
        # invested = [x.Symbol for x in self.Portfolio.Values if x.Invested]
        # openOrders = [self.Transactions.GetOpenOrders(o) for oo in invested for o in oo]
        # for order in openOrders:
        #     if order.Symbol not in invested:
        # self.Transactions.CancelOpenOrders(order.Symbol, "CancelNakedOrder")
        # if order.Type == OrderType.StopMarket:
        #     self.Transactions.CancelOpenOrders(order.Symbol, "CancelNakedOrder")

        # self.Transactions.GetOpenOrderTickets()
        # OrderTicket.ToString()
        # self.Transactions.GetOrderTicket()
        # self.Transactions.CancelOpenOrders()

    def onData(self, data):
        if not self.tradeBookLoaded:
            self.tradeBookLoaded = self.tradeBook.load()
        if self.Time.minute % 2 == 0:
            self.tradeBook.dump()
            self.Debug(f"{self.tradeBook.book} dumped")

    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status == OrderStatus.Filled:
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            action, alpha = Config.splitTag(order.Tag)
            if action in ["Liquidated", "StoppedOut", "PartiallyOut"]:
                Config.clearTrade(alpha)
                # self.cleanLeftOversIfPresent()
                if self.tradeBook.tradeExists(alpha):
                    self.tradeBook.dropTrade(alpha)
            # elif action in ["PartiallyOut"]:
            #     Config.clearTrade(alpha)
            #     if self.tradeBook.tradeExists(alpha):
            #         self.tradeBook.dropTrade(alpha)

    def getTradeBook(self):
        tradeBook = TradeBook(self)
        tradeBook.load()
        if tradeBook.book:
            self.Debug(tradeBook)
        return tradeBook

    def getAlphasToUse(self):
        alphas = []
        tpv = self.Portfolio.TotalPortfolioValue
        for alpha in Config.STRATS:
            stop = Config.STOP_LOSSES[alpha]
            qty = (Config.POSITION_RISK * tpv) / stop
            if qty >= 0.1:
                alphas.append(alpha)
        return alphas

    def getAlphaSymbolMap(self):
        return {
            "TurnaroundTuesday": self.SPX500USD,
            "FridayGoldRush": self.XAUUSD,
            "InterestsOverWeekEnd": self.DE10YBEUR,
            "ShortSummer": self.DE30EUR,
            "EuroBoost": self.EURUSD,
            "EuroBust": self.EURUSD,
            "PreFOMCAnnouncementDrift": self.SPX500USD,
            "BuyTripleWitching": self.SPX500USD,
            "WindowDressing": self.SPX500USD,
            "SellTripleWitching": self.US30USD,
            # "ShortSuperstar":self.DE30EUR,
            "TaxGameLONG": self.EURUSD,
            "TaxGameSHORT": self.EURUSD,
            "XMasRally": self.SPX500USD,
        }

    def getSymbolRounding(self):
        return {
            self.DE30EUR: 1,
            self.SPX500USD: 1,
            self.US30USD: 1,
            self.DE10YBEUR: 0,
            self.XAUUSD: 0,
            self.EURUSD: 0,
        }

    def initializeAlphas(self) -> None:
        # self.cleanLeftOversIfPresent()
        self.alphas = self.getAlphasToUse()
        self.AlphaTradingCalendar = TradingCalendar(self, t0=self.Time)
        self.AlphaTradingCalendar.scheduleAlphas()

    def cleanLeftOversIfPresent(self):
        # Symbols Invested
        symbolsInvested = [x.Symbol for x in self.Portfolio.Values if x.Invested]
        # All tradable Symbols
        symbolAlphaMap = Config.reverseDict(self.alphaSymbolMap)
        dif = set(symbolAlphaMap.keys()) - set(symbolsInvested)

        self.Debug([s.ToString() for s in dif])
        for symbol in dif:
            for alpha in symbolAlphaMap[symbol]:
                self.Debug(f"{alpha} -- {symbol.ToString()}")
                Config.clearTrade(alpha)
            # self.Debug(f"Cleaned leftovers for {symbol.Value}")

    def killAllScheduledEvents(self):
        if self.scheduledEvents:
            for alpha in self.scheduledEvents.keys():
                for event in self.scheduledEvents[alpha]:
                    self.Schedule.Remove(event)
            self.scheduledEvents = {}
            self.Debug("Events killed")

    def scheduleAlphaEvents(self):
        self.killAllScheduledEvents()
        self.initializeAlphas()

        if self.debugMode == "trade":
            self.debug()
        if self.debugMode == "tradeSlow":
            self.debugSlow()

        for alpha in self.AlphaTradingCalendar.AlphaInstances.keys():

            # appending events to keep track of them, to kill later
            if alpha not in self.scheduledEvents:
                self.scheduledEvents[alpha] = []

            instance: AlphaSettings = self.AlphaTradingCalendar.AlphaInstances[alpha]
            for frm, to in instance.holdFromTo:

                if frm > self.Time:

                    entryEvent: ScheduledEvent = self.Schedule.On(
                        f"Entry{alpha}",
                        self.DateRules.On(frm),
                        self.TimeRules.At(frm.hour, frm.minute),
                        instance.emitEntryInsight,
                    )
                    self.scheduledEvents[alpha].append(entryEvent)

                if to > self.Time:

                    exitEvent: ScheduledEvent = self.Schedule.On(
                        f"Exit{alpha}",
                        self.DateRules.On(to),
                        self.TimeRules.At(to.hour, to.minute),
                        instance.emitExitInsight,
                    )
                    self.scheduledEvents[alpha].append(exitEvent)

        # Save Schedule to hdf
        self.AlphaTradingCalendar.saveSchedule()

    def debug(self):
        newHoldingRange = []
        for i in range(20):
            o = self.Time + rd(minutes=i + 1)
            c = self.Time + rd(minutes=i + 2)

            newHoldingRange.append((o.replace(microsecond=0), c.replace(microsecond=0)))

        for alpha in self.AlphaTradingCalendar.AlphaInstances.keys():
            instance: AlphaSettings = self.AlphaTradingCalendar.AlphaInstances[alpha]
            instance._holdFromTo.extend(newHoldingRange)

    def debugSlow(self):
        newHoldingRange = []
        for i in range(2):
            o = self.Time + rd(minutes=i + 1)
            c = self.Time + rd(minutes=i + 2)

            newHoldingRange.append((o.replace(microsecond=0), c.replace(microsecond=0)))

        # for alpha in self.AlphaTradingCalendar.AlphaInstances.keys():
        alphas = list(self.AlphaTradingCalendar.AlphaInstances.keys())
        for i in range(2):
            alpha = random.choice(alphas)
            instance: AlphaSettings = self.AlphaTradingCalendar.AlphaInstances[alpha]
            instance._holdFromTo.extend(newHoldingRange)


class Sma:
    """Contains data specific to a symbol required by this model"""

    def __init__(self, algorithm, symbol, window, resolution):
        self.algorithm = algorithm
        self.symbol = symbol
        self.window = window
        self.resolution = resolution
        # self.sma = self.algorithm.SMA(self.symbol, 34, Resolution.Daily)
        self.sma = SimpleMovingAverage(self.window)
        self.algorithm.RegisterIndicator(self.symbol, self.sma, self.resolution)
        self.warmUp()

    def warmUp(self):
        hist = self.algorithm.History(self.symbol, self.window, self.resolution)
        if not hist.empty:
            for i, row in hist.loc[self.symbol].iterrows():
                self.sma.Update(i, row["close"])

    @property
    def tradingBelow(self):
        return self.algorithm.Securities[self.symbol].Close < self.sma.Current.Value

    @property
    def IsReady(self):
        return self.sma.IsReady
