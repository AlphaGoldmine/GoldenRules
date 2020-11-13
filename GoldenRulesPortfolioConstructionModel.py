from math import floor
from decimal import Decimal

class GoldenRulesPortfolioConstructionModel(PortfolioConstructionModel):

    def __init__(self, algorithm, symbolDataBySymbol, positionRisk):
        self.algorithm = algorithm
        self.symbolDataBySymbol = symbolDataBySymbol
        self.positionRisk = positionRisk
        
    def CreateTargets(self, algorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        targets = []
        for insight in insights:

            direction = 1 if insight.Direction == InsightDirection.Up else -1 if insight.Direction == InsightDirection.Down else 0

            #TODO if portfolio will be expanded with more forex symbols, change that line
            if str(insight.Symbol) == "EURUSD":
                mpv = 0.0001
            else:
                mpv = self.symbolDataBySymbol[insight.Symbol].mpv
            
            stop = self.algorithm.stopLosses[insight.SourceModel]
            qty = floor((self.positionRisk * tpv) / (stop * mpv)) * direction

            target = Target(insight.Symbol, qty, insight.SourceModel, stop, mpv)

            OrderManager.placeMarketsAndStops(algorithm, target)
        
        return targets
    
    def manageOrders(self):
        pass


class Target:
    def __init__(self, Symbol, Quantity, Strategy, stop, mpv):
        self.Symbol = Symbol
        self.Quantity = Quantity
        self.Strategy = Strategy
        self.stop = stop
        self.mpv = mpv

class OrderManager:
    @staticmethod
    def placeMarketsAndStops(self, algorithm, target):
        marketTicket = algorithm.MarketOrder(target.Symbol, target.Quantity)

        if not algorithm.Portfolio[target.Symbol].Invested:
            rd = abs(Decimal(str(target.mpv)).as_tuple().exponent)
            stopMarket = algorithm.StopMarketOrder(target.Symbol, -1*target.Quantity, round((marketTicket.AverageFillPrice - target.stop * target.mpv), rd))