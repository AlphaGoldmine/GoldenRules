from QCImports import *
from AlphaModels import *
from BasicUniverseSelectionModel import BasicUniverseSelectionModel
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from LoggingFramework import TradingActivityLogger
from apiSecrets import apiKey, oandaTocken

apiKey = "8fCVU4TZAY69rALkByHuT0a5KZ32s71Y"
oandaTocken = "Bearer a680af6899b8aa9b46d8fbfaa247aa32-972acce1bf20cfa0b87e9f721b7ae1fc"

import pandas as pd
import json

class GoldenRules(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2020, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(100000)  # Set Strategy Cash
        self.positionRisk = 0.03 # Set max portfolio loss percentage per trade

        self.backtest = False

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        # self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)
        
        self.SetUniverseSelection(BasicUniverseSelectionModel(self))

        self.fedStatemtents = []
        self.getFedStatemtents()
        self.setAlphas(self.fedStatemtents)
        self.stopLosses = self.getStrategyStopLosses()

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())
        # self.tradeBook = TradeBook(self, oandaTocken)

        if not self.backtest:
            self.Schedule.On(self.DateRules.EveryDay(), self.TimeRules.At(1,0), self.getFedStatemtents)
    
    def getFedStatemtents(self, url="https://api.alpha.stein.ovh/market/alternative/cbstatements"):
        data = pd.DataFrame(json.loads(self.Download(url, {'apikey': apiKey}))["rows"])
        data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        statement = (data["type"] != "Minutes") & (data["type"] != "") & (data["status"] == "") & (data["bank"] == "FED")
        self.fedStatemtents = list(data[statement]["datetime"])

    def OnData(self, data):
        if self.Time.minute % 5 == 0:
            for key in data.Keys:
                if str(key) == "XAUUSD" or str(key) == "DE10YBEUR":
                    self.Liquidate(key, "#Liquidate#ALHPA")

    def OnOrderEvent(self, orderEvent):
        # push fill and cancel events
        if orderEvent.Status == OrderStatus.Filled or orderEvent.Status == OrderStatus.Canceled:
            if not self.backtest:
                order = self.Transactions.GetOrderById(orderEvent.OrderId)
                TradingActivityLogger.pushFillCancelEvent(self, order, orderEvent)
        
            # if orderEvent.Status == OrderStatus.Filled:
            #     order = self.Transactions.GetOrderById(orderEvent.OrderId)
            #     self.tradeBook.updateTrade(order, orderEvent)


            
    def setAlphas(self, fedStatemtents):
        # self.AddAlpha(TurnaroundTuesday())
        self.AddAlpha(FridayGoldRush())
        self.AddAlpha(InterestsOverWeekEnd())
        # self.AddAlpha(ShortSummer())
        # self.AddAlpha(EuroBoost(fedStatemtents))
        # self.AddAlpha(EuroBust(fedStatemtents))
        # self.AddAlpha(PreFOMCAnnouncementDrift(fedStatemtents))
        # self.AddAlpha(BuyTripleWitching())
        # self.AddAlpha(WindowDressing())
        # self.AddAlpha(SellTripleWitching())
        # self.AddAlpha(ShortSuperstar())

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
        }