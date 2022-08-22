from System import DayOfWeek
from AlgorithmImports import *

from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from RiskManager import RiskManager
from RiskManagementModel import StopLossRiskManagementModel
import Config

from AlphaTradingCalendar import TradingCalendar
from Alphas import AlphaSettings

from dateutil.relativedelta import relativedelta as rd
import random
import numpy as np
import api


class GoldenRules(QCAlgorithm):
    debugMode = "tradeReverse"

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

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self))
        self.SetExecution(ImmediateExecutionModel())
        self.AddRiskManagement(StopLossRiskManagementModel(self))

        # self.riskManager = RiskManager(self)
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

    # def OnData(self, data: Slice) -> None:
    #     self.riskManager.onData(data)

    def OnOrderEvent(self, event: OrderEvent):
        if event.Status == OrderStatus.Filled:
            order = self.Transactions.GetOrderById(event.OrderId)
            action, alpha = Config.splitTag(order.Tag)
            if action in ["STOP", "EXIT"]:
                api.closeTrade(alpha)
            elif action == "ENTRY":
                risk = Config.STOP_LOSSES[alpha] * Config.VOLATILITY_MULTIPLIER
                stopLoss = self.getStopPrice(event, risk)
                trade = api.TradeRequest(
                    alpha=alpha, quantity=event.Quantity, stopLoss=stopLoss
                )
                api.openTrade(trade)
                self.Debug(f"fillPrice: {event.FillPrice}, {trade.__dict__}")

    def getStopPrice(self, event, risk):
        stopPrice = event.FillPrice + np.sign(-1 * event.Quantity) * risk
        try:
            n = len(str(self.Securities[event.Symbol].Close).split(".")[1])
        except (IndexError):
            n = 0
        return round(stopPrice, n)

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
        if self.debugMode == "tradeReverse":
            self.debugReverse()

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
        for i in range(2):
            o = self.Time + rd(minutes=i + 1)
            c = self.Time + rd(minutes=i + 3)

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

    def debugReverse(self):
        newHoldingRange = []
        o = self.Time + rd(minutes=1)
        c = self.Time + rd(minutes=10)

        newHoldingRange.append([o.replace(microsecond=0), c.replace(microsecond=0)])

        alphas = list(self.AlphaTradingCalendar.AlphaInstances.keys())

        for alpha in alphas:
            if alpha == "TaxGameSHORT":
                newHoldingRange[0][0] += rd(minutes=1)
                newHoldingRange[0][1] += rd(minutes=1)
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
