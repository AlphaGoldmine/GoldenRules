from GoldenRulesUniverseSelectionModel import GoldenRulesUniverseSelectionModel
from GoldenRulesPortfolioConstructionModel import GoldenRulesPortfolioConstructionModel
from AlphaModels import *

class GoldenRules(QCAlgorithm):
    
    def Initialize(self):
        self.SetStartDate(2009, 12, 25)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        self.SetCash(100000)  # Set Strategy Cash
        self.positionRisk = 0.03 # Set max portfolio loss percentage per trade

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)
        
        self.SetUniverseSelection(GoldenRulesUniverseSelectionModel(self))
        
        self.symbolDataBySymbol = {}
        self.stopLosses = {}

        self.setAlphas()

        self.SetPortfolioConstruction(
            GoldenRulesPortfolioConstructionModel(self, self.symbolDataBySymbol, self.positionRisk)
            )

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
        # self.AddAlpha(TurnaroundTuesday())
        # self.AddAlpha(FridayGoldRush())
        # self.AddAlpha(InterestsOverWeekEnd())
        self.AddAlpha(ShortSummer())
        

        self.setStrategyStopLosses()

    def setStrategyStopLosses(self):
        self.stopLosses = {
            "TurnaroundTuesday": 50,
            "FridayGoldRush": 50,
            "InterestsOverWeekEnd": 2,
            "ShortSummer": 80
        }
    

class SymbolData:
    '''Contains data specific to a symbol required by this model'''
    def __init__(self, algorithm, symbol):
        self.algorithm = algorithm
        self.symbol = symbol
        
        if str(self.symbol) != "EURUSD":
            self.mpv = self.algorithm.Securities[self.symbol].MinimumPriceVariation
            self.cm = self.algorithm.Securities[self.symbol].ContractMultiplier
        else:
            self.mpv = None
            self.cm = None


class OpenPositions:
    def __init__(self, strategy="", qty=0):
        self.Strategy = strategy
        self.Quantity = qty