from datetime import timedelta
from System import DayOfWeek
from QCImports import *

from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel

from AlphaTradingCalendar import TradingCalendar

from Alphas import AlphaSettings
import Config


class GoldenRules(QCAlgorithm):
    def Initialize(self):
        # self.SetStartDate(2020, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        # self.SetCash(1000)  # Set Strategy Cash
        self.positionRisk = Config.POSITION_RISK

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        # self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)

        # Add Cfds
        self.DE30EUR = self.AddCfd("DE30EUR").Symbol
        self.DE10YBEUR = self.AddCfd("DE10YBEUR").Symbol
        self.SPX500USD = self.AddCfd("SPX500USD").Symbol
        self.US30USD = self.AddCfd("US30USD").Symbol
        self.XAUUSD = self.AddCfd("XAUUSD").Symbol

        # Add Forex
        self.EURUSD = self.AddForex("EURUSD").Symbol

        self.stopLosses = self.getStrategyStopLosses()
        self.alphas = self.getAlphasToUse()
        self.alphaSymbolMap = self.getAlphaSymbolMap()
        self.symbolRounding = self.getSymbolRounding()

        # IMPORTANT --- PART Doesnt Work Yet
        # FULL, PART
        self.LiquidationMode = "FULL"
        self.Debug(f"Set LiquidationMode to: {self.LiquidationMode}")
        # IMPORTANT --- PART Doesnt Work Yet

        self.SetPortfolioConstruction(
            BasicPortfolioConstructionModel(self, self.positionRisk)
        )

        self.SetExecution(ImmediateExecutionModel())

        # SMA with warmUp for TurnaroundTuesday, as the abbriviation TTSMA suggests
        self.TTSMA = Sma(self, self.SPX500USD, 34, Resolution.Daily)

        self.scheduledEvents = {}
        self.AlphaTradingCalendar = None
        self.scheduleAlphaEvents()

        self.Schedule.On(
            self.DateRules.Every(DayOfWeek.Sunday),
            self.TimeRules.At(hour=12, minute=0),
            self.scheduleAlphaEvents,
        )

        # Maintaining HardDisk Flag Database. Just in case, removing leftovers,
        # to avoid useless exit insights
        self.Schedule.On(
            self.DateRules.EveryDay(),
            # self.TimeRules.At(hour=17, minute=0),
            self.TimeRules.Every(timedelta(minutes=1)),
            self.cleanLeftOversIfPresent,
        )

    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status == OrderStatus.Filled:
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            action, alpha = Config.splitTag(order.Tag)
            if action in ["Liquidated", "StoppedOut", "PartiallyOut"]:
                self.cleanLeftOversIfPresent()

    def getAlphasToUse(self):
        alphas = []
        tpv = self.Portfolio.TotalPortfolioValue
        for alpha in Config.STRATS:
            stop = self.stopLosses[alpha]
            qty = (self.positionRisk * tpv) / stop

            if qty >= 1:
                alphas.append(alpha)
        return alphas

    def getStrategyStopLosses(self):
        return {
            "TurnaroundTuesday": 50,
            "FridayGoldRush": 50,
            "InterestsOverWeekEnd": 20,
            "ShortSummer": 600,
            "EuroBoost": 0.0100,
            "EuroBust": 0.0250,
            "PreFOMCAnnouncementDrift": 40,
            "BuyTripleWitching": 100,
            "WindowDressing": 100,
            "SellTripleWitching": 350,
            "ShortSuperstar": 70,
            "TaxGameLONG": 0.006,
            "TaxGameSHORT": 0.012,
            "XMasRally": 100,
        }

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
        self.alphas = self.getAlphasToUse()
        self.AlphaTradingCalendar = TradingCalendar(self, t0=self.Time)
        self.AlphaTradingCalendar.scheduleAlphas()
        Config.initializeAlphasInUse()
        self.cleanLeftOversIfPresent()

    def cleanLeftOversIfPresent(self):
        symbolsInvested = [x.Symbol for x in self.Portfolio.Values if x.Invested]
        symbolAlphaMap = Config.reverseDict(self.alphaSymbolMap)
        dif = set(symbolAlphaMap.keys()) - set(symbolsInvested)
        for symbol in dif:
            for alpha in symbolAlphaMap[symbol]:
                Config.clearTrade(alpha)
            # self.Debug(f"Cleaned leftovers for {symbol.Value}")

    def scheduleAlphaEvents(self):

        # kill all events
        if self.scheduledEvents:
            for alpha in self.scheduledEvents.keys():
                for event in self.scheduledEvents[alpha]:
                    self.Schedule.Remove(event)
            self.scheduledEvents = {}
            # self.Debug("Events killed")

        self.initializeAlphas()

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
