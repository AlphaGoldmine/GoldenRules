from QCImports import *
from AlphaModels import *
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from LoggingFramework import Config, TradingActivityLogger
from TradeBook import TradeBook
import pandas as pd
import json, re
from datetime import timedelta


class GoldenRules(QCAlgorithm):
    confJsonPath="/Lean/Launcher/bin/Debug/config.json"
    def Initialize(self):
        #====================================
        # read config.json
        self.confJson = self.readConfig()
        self.apiKey = self.confJson['AG_APIKEY']
        self.apiUrl = self.confJson["AG_APIURL"]
        self.oandaToken = "Bearer " + self.confJson['oanda-access-token']
        self.oandaUrl = self.confJson["oandaUrl"]
        self.accId = self.confJson["oanda-account-id"]
        #====================================



        self.SetStartDate(2020, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(1000)  # Set Strategy Cash
        self.positionRisk = 0.05  # Set max portfolio loss percentage per trade

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)

        
        self.debug = "trade"
        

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
        self.setAlphas(self.fedStatemtents,self.debug)
        self.stopLosses = self.getStrategyStopLosses()

        self.tradeBook = TradeBook(self, self.oandaToken, self.oandaUrl, self.accId, self.apiKey)
        self.tradeBook.syncDB()

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())

        self.Schedule.On(self.DateRules.EveryDay(),self.TimeRules.At(1,0),self.getFedStatemtents)
        self.Schedule.On(self.DateRules.EveryDay(),self.TimeRules.At(1,0),self.tradeBook.syncDB)
        
        if self.debug=="trade": self.Schedule.On(self.DateRules.EveryDay(),self.TimeRules.Every(timedelta(minutes=1)),self.Liquidate)

    def readConfig(self):
        with open(self.confJsonPath,"r") as f:
            return json.loads(re.sub("\s//.*", "", ''.join(line for line in f), flags=re.MULTILINE))

    def getFedStatemtents(self, url=Config.cbstatementsUrl):
        data = pd.DataFrame(json.loads(self.Download(url,{'apiKey':self.apiKey}))["rows"])
        data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        self.fedStatemtents = list(data["datetime"])

    def OnOrderEvent(self, orderEvent):
        # push fill and cancel events
        if orderEvent.Status == OrderStatus.Filled or orderEvent.Status == OrderStatus.Canceled:
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            TradingActivityLogger.pushFillCancelEvent(self, order, orderEvent)

            if orderEvent.Status == OrderStatus.Filled:
                self.tradeBook.openTradeBook(order, orderEvent)

    def setAlphas(self, fedStatemtents, debug):
        self.AddAlpha(TurnaroundTuesday(self.SPX500USD,debug))
        self.AddAlpha(FridayGoldRush(self.XAUUSD,debug))
        self.AddAlpha(InterestsOverWeekEnd(self.DE10YBEUR,debug))
        self.AddAlpha(ShortSummer(self.DE30EUR,debug))
        self.AddAlpha(EuroBoost(self.EURUSD,fedStatemtents,debug))
        self.AddAlpha(EuroBust(self.EURUSD,fedStatemtents,debug))
        self.AddAlpha(PreFOMCAnnouncementDrift(self.SPX500USD,fedStatemtents,debug))
        self.AddAlpha(BuyTripleWitching(self.SPX500USD,debug))
        self.AddAlpha(WindowDressing(self.SPX500USD,debug))
        self.AddAlpha(SellTripleWitching(self.US30USD,debug))
        # self.AddAlpha(ShortSuperstar(self.DE30EUR,debug))
        self.AddAlpha(TaxGameLONG(self.EURUSD,debug))
        self.AddAlpha(TaxGameSHORT(self.EURUSD,debug))
        self.AddAlpha(XMasRally(self.SPX500USD,debug))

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
            "XMasRally": 100,
        }
