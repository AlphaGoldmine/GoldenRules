from QCImports import *
from AlphaModels import *
# from BasicUniverseSelectionModel import BasicUniverseSelectionModel
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from LoggingFramework import Config, TradingActivityLogger
from TradeBook import TradeBook
import pandas as pd
import json
import os


class GoldenRules(QCAlgorithm):
    oandaToken = f"Bearer {os.getenv('OANDA_KEY')}"
    apiKey = os.getenv("ALPHA_APIKEY")

    def Initialize(self):
        self.SetStartDate(2020, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(100000)  # Set Strategy Cash
        self.positionRisk = 0.03  # Set max portfolio loss percentage per trade

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)

        # self.SetUniverseSelection(BasicUniverseSelectionModel(self))
        
        # Add Cfds
        self.DE30EUR = self.AddCfd("DE30EUR").Symbol
        self.DE10YBEUR = self.AddCfd("DE10YBEUR").Symbol
        self.SPX500USD = self.AddCfd("SPX500USD").Symbol
        self.US30USD = self.AddCfd("US30USD").Symbol
        self.XAUUSD = self.AddCfd("XAUUSD").Symbol
        
        # Add Forex
        self.EURUSD = self.AddForex("EURUSD").Symbol

        self.fedStatemtents = []
        self.getFedStatemtents()
        self.setAlphas(self.fedStatemtents)
        self.stopLosses = self.getStrategyStopLosses()

        self.tradeBook = TradeBook(self, self.oandaToken, self.apiKey)
        self.tradeBook.syncDB()

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())

        self.Schedule.On(self.DateRules.EveryDay(),self.TimeRules.At(1,0),self.getFedStatemtents)
        self.Schedule.On(self.DateRules.EveryDay(),self.TimeRules.At(1,0),self.tradeBook.syncDB)

    def getFedStatemtents(self, url=Config.cbstatementsUrl):
        data = pd.DataFrame(json.loads(self.Download(url,{'apiKey':self.apiKey}))["rows"])
        data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        self.fedStatemtents = list(data["datetime"])
#=========================================================
# DEBUG
    def OnData(self, data):
        if self.Time.minute % 5 == 0:
            for key in data.Keys:
                if str(key) == "XAUUSD" or str(key) == "DE10YBEUR":
                    self.Liquidate(key, "#Liquidate#ALHPA")
#=========================================================

    def OnOrderEvent(self, orderEvent):
        # push fill and cancel events
        if orderEvent.Status == OrderStatus.Filled or orderEvent.Status == OrderStatus.Canceled:
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            TradingActivityLogger.pushFillCancelEvent(self, order, orderEvent)

            if orderEvent.Status == OrderStatus.Filled:
                self.tradeBook.openTradeBook(order, orderEvent)

    def setAlphas(self, fedStatemtents):
        # self.AddAlpha(TurnaroundTuesday(self.SPX500USD))
        self.AddAlpha(FridayGoldRush(self.XAUUSD))
        # self.AddAlpha(InterestsOverWeekEnd(self.DE10YBEUR))
        # self.AddAlpha(ShortSummer(self.DE30EUR))
        # self.AddAlpha(EuroBoost(self.EURUSD, fedStatemtents))
        # self.AddAlpha(EuroBust(self.EURUSD, fedStatemtents))
        # self.AddAlpha(PreFOMCAnnouncementDrift(self.SPX500USD, fedStatemtents))
        # self.AddAlpha(BuyTripleWitching(self.SPX500USD))
        # self.AddAlpha(WindowDressing(self.SPX500USD))
        # self.AddAlpha(SellTripleWitching(self.US30USD))
        # self.AddAlpha(ShortSuperstar(self.DE30EUR))
        # self.AddAlpha(TaxGameLONG(self.EURUSD))
        # self.AddAlpha(TaxGameSHORT(self.EURUSD))
        # self.AddAlpha(XMasRally(self.SPX500USD))

    def getStrategyStopLosses(self):
        return {
            "TurnaroundTuesday": 50,
            "FridayGoldRush": 50,
            "InterestsOverWeekEnd": 20,
            "ShortSummer": 100,
            "EuroBoost": 0.0100,
            "EuroBust": 0.0250,
            "PreFOMCAnnouncementDrift": 40,
            "BuyTripleWitching": 100,
            "WindowDressing": 100,
            "SellTripleWitching": 350,
            "ShortSuperstar": 70,
            "TaxGameLONG": 0.006,
            "TaxGameSHORT": 0.012,
            "XMasSPY": 100,
        }
