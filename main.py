from BasicUniverseSelectionModel import BasicUniverseSelectionModel
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from AlphaModels import *
from LoggingFramework import TradingActivityLogger
from apiSecrets import apiKey
import pandas as pd
import json

class GoldenRules(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2000, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(100000)  # Set Strategy Cash
        self.positionRisk = 0.03 # Set max portfolio loss percentage per trade

        self.backtest = True

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)
        
        self.SetUniverseSelection(BasicUniverseSelectionModel(self))

        self.tal = TradingActivityLogger(self)
        
        self.fedStatemtents = []
        self.getFedStatemtents()
        self.setAlphas(self.fedStatemtents)
        self.stopLosses = self.getStrategyStopLosses()

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())
        
        if not self.backtest:
            self.Schedule.On(self.DateRules.EveryDay(), self.TimeRules.At(1,0), self.getFedStatemtents)
    
    def getFedStatemtents(self):
        url = "https://api.alpha.stein.ovh/market/alternative/cbstatements"
        data = pd.DataFrame(json.loads(self.Download(url, {'apikey': apiKey}))["rows"])
        
        
        data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        statement = (data["type"] != "Minutes") & (data["type"] != "") & (data["status"] == "") & (data["bank"] == "FED")
        self.fedStatemtents = list(data[statement]["datetime"])

    
    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status == OrderStatus.Filled:
            if not self.Portfolio[orderEvent.Symbol].Invested:
                
                # just in case, self.Liquidate cancels all orders already, but in case we change it
                # Do we even need it though...
                self.Transactions.CancelOpenOrders(orderEvent.Symbol, "StopNotTriggert")
                # self.openPositions.pop(orderEvent.Symbol, None)
          
            if not self.backtest:
                order = self.Transactions.GetOrderById(orderEvent.OrderId)
                self.tal.pushFillCancelEvent(order, orderEvent)

            
    def setAlphas(self, fedStatemtents):
        self.AddAlpha(TurnaroundTuesday())
        self.AddAlpha(FridayGoldRush())
        self.AddAlpha(InterestsOverWeekEnd())
        self.AddAlpha(ShortSummer())
        self.AddAlpha(EuroBoost(fedStatemtents))
        self.AddAlpha(EuroBust(fedStatemtents))
        self.AddAlpha(PreFOMCAnnouncementDrift(fedStatemtents))
        self.AddAlpha(BuyTripleWitching())
        self.AddAlpha(WindowDressing())
        self.AddAlpha(SellTripleWitching())
        # self.AddAlpha(ShortSuperstar())

    def getStrategyStopLosses(self):
        return {
            "TurnaroundTuesday": 50,
            "FridayGoldRush": 50,
            "InterestsOverWeekEnd": 2,
            "ShortSummer": 100,
            "EuroBoost": 0.0100,
            "EuroBust": 0.0250,
            "PreFOMCAnnouncementDrift": 40,
            "BuyTripleWitching": 100,
            "WindowDressing": 100,
            "SellTripleWitching": 350,
            "ShortSuperstar": 70,
        }