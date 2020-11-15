from BasicUniverseSelectionModel import BasicUniverseSelectionModel
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from AlphaModels import *
from LoggingFrameWork import TradingActivityLogger
import re

class GoldenRules(QCAlgorithm):
    def Initialize(self):
        self.SetStartDate(2000, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(100000)  # Set Strategy Cash
        self.positionRisk = 0.03 # Set max portfolio loss percentage per trade

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)
        
        self.SetUniverseSelection(BasicUniverseSelectionModel(self))
        
        self.openPositions = {}

        self.setAlphas()
        self.stopLosses = self.getStrategyStopLosses()
        

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())
    
    def OnOrderEvent(self, orderEvent):
        if orderEvent.Status == OrderStatus.Filled:
            if not self.Portfolio[orderEvent.Symbol].Invested:
                
                # just in case, self.Liquidate cancels all orders already, but in case we change it
                # Do we even need it though...
                self.Transactions.CancelOpenOrders(orderEvent.Symbol, "StopNotTriggert")
                self.openPositions.pop(orderEvent.Symbol, None)

            order = self.Transactions.GetOrderById(orderEvent.orderId)
            spilthash = re.compile(r"#(\w+)")
            
            try:
                action, alpha = spilthash.findall(order.Tag)
            
                if action == "Entry":
                    TradingActivityLogger.pushOpenPosition(self, order, orderEvent, alpha)
                elif action == "StoppedOut" or action == "Liquidated":
                    TradingActivityLogger.pushClosedPosition(self, order, orderEvent, alpha)
                else:
                    self.Debug(f"Tag:{repr(order.Tag)} is not implemented in TradingActivityLogger")
            except:
                #TODO if tag contains unexpected information, log every order object as json
                self.Debug(f"Split on Tag: {repr(order.Tag)} was not possible or whatever...")
                pass

            
    def setAlphas(self):
        self.AddAlpha(TurnaroundTuesday())
        self.AddAlpha(FridayGoldRush())
        self.AddAlpha(InterestsOverWeekEnd())
        self.AddAlpha(ShortSummer())
        self.AddAlpha(EuroBoost())
        self.AddAlpha(EuroBust())
        self.AddAlpha(PreFOMCAnnouncementDrift())
        self.AddAlpha(BuyTripleWitching())
        self.AddAlpha(WindowDressing())
        self.AddAlpha(SellTripleWitching())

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
            "SellTripleWitching": 350
        }