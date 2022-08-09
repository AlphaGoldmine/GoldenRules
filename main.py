from System import DayOfWeek
from AlgorithmImports import *

from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from RiskManager import RiskManager
import Config

from AlphaTradingCalendar import TradingCalendar
from Alphas import AlphaSettings
from tradeBook import TradeBook

from dateutil.relativedelta import relativedelta as rd
import random
import numpy as np


class GoldenRules(QCAlgorithm):
    debugMode = "tradeSlow"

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

        self.alphaSymbolMap = self.getAlphaSymbolMap()
        self.symbolRounding = self.getSymbolRounding()

        # Necessary to calculate position sizes through out the algorithm
        self.tradeBook = TradeBook(self)
        self.tradeBook.load()

        self.SetPortfolioConstruction(
            BasicPortfolioConstructionModel(self, self.tradeBook)
        )

        self.SetExecution(ImmediateExecutionModel())

        self.riskManager = RiskManager(self, self.tradeBook)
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

    def OnData(self, data: Slice) -> None:
        self.riskManager.onData(data)

    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status == OrderStatus.Filled:
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            action, alpha = Config.splitTag(order.Tag)
            if action in ["Liquidated", "StoppedOut", "PartiallyOut"]:
                self.tradeBook.closeTrade(alpha)
            elif action == "Entry":
                trade = self.tradeBook.getTrade(alpha)
                trade.stopLoss = self.getStopPrice(orderEvent.FillPrice, trade)
                self.tradeBook.openTrade(alpha)

    def getStopPrice(self, fillPrice, trade):
        fillPrice + np.sign(-1 * trade.quantity) * trade.stop
        try:
            n = len(str(self.algo.Securities[trade.symbol].Close).split(".")[1])
        except (IndexError):
            n = 0
        stopPrice = round(stopPrice, n)
        return stopPrice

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
        self.AlphaTradingCalendar = TradingCalendar(self, t0=self.Time)
        self.AlphaTradingCalendar.scheduleAlphas()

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
            for start, end in instance.holdFromTo:

                if start > self.Time:

                    entryEvent: ScheduledEvent = self.Schedule.On(
                        f"Entry{alpha}",
                        self.DateRules.On(start),
                        self.TimeRules.At(start.hour, start.minute),
                        instance.emitEntryInsight,
                    )
                    self.scheduledEvents[alpha].append(entryEvent)

                if end > self.Time:

                    exitEvent: ScheduledEvent = self.Schedule.On(
                        f"Exit{alpha}",
                        self.DateRules.On(end),
                        self.TimeRules.At(end.hour, end.minute),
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
        # for i in range(1):
        o = self.Time + rd(minutes=2)
        c = self.Time + rd(minutes=10)

        newHoldingRange.append((o.replace(microsecond=0), c.replace(microsecond=0)))

        # for alpha in self.AlphaTradingCalendar.AlphaInstances.keys():
        alphas = list(self.AlphaTradingCalendar.AlphaInstances.keys())
        alphas = random.sample(alphas, 3)
        for alpha in alphas:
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
