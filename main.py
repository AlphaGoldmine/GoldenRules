from BasicUniverseSelectionModel import BasicUniverseSelectionModel
from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel
from AlphaModels import *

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
        
        self.symbolDataBySymbol = {}

        self.setAlphas()
        self.stopLosses = self.getStrategyStopLosses()
        

        self.SetPortfolioConstruction(BasicPortfolioConstructionModel(self, self.positionRisk))

        self.SetExecution(ImmediateExecutionModel())
    
    def OnOrderEvent(self, order):
        if order.Status == OrderStatus.Filled:
            if not self.Portfolio[order.Symbol].Invested:
                self.Transactions.CancelOpenOrders(order.Symbol, "StopNotTriggert")

    def OnSecuritiesChanged(self, changes):
        for added in changes.AddedSecurities:
            symbol = added.Symbol
            if symbol not in self.symbolDataBySymbol:
                self.symbolDataBySymbol[symbol] = SymbolData(self, symbol)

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
    

# TODO implement this class if needed. NOT IMPLEMENTED YET
class SymbolData:
    '''Contains data specific to a symbol required by this model'''
    def __init__(self, algorithm, symbol):
        self.algorithm = algorithm
        self.symbol = symbol
        
        # if str(self.symbol) != "EURUSD":
        #     self.mpv = self.algorithm.Securities[self.symbol].MinimumPriceVariation
        #     self.cm = self.algorithm.Securities[self.symbol].ContractMultiplier
        # else:
        #     self.mpv = None
        #     self.cm = None

# TODO Implement this class for reporting reasons or other stuff. NOT IMPLEMENTED YET
class OpenPositions:
    def __init__(self, strategy="", qty=0):
        self.Strategy = strategy
        self.Quantity = qty