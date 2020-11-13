from math import floor
import numpy as np

class BasicPortfolioConstructionModel(PortfolioConstructionModel):

    def __init__(self, algorithm, positionRisk):
        self.algorithm = algorithm
        self.positionRisk = positionRisk
        
    def CreateTargets(self, algorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        targets = []
        for insight in insights:

            direction = 1 if insight.Direction == InsightDirection.Up else -1 if insight.Direction == InsightDirection.Down else 0

            stop = self.algorithm.stopLosses[insight.SourceModel]
            qty = floor((self.positionRisk * tpv) / stop) * direction

            target = Target(insight.Symbol, qty, insight.SourceModel, stop,)

            OrdersManager.placeMarketsAndStops(algorithm, target)
        
        return targets
    
class Target:
    def __init__(self, Symbol, Quantity, Strategy, stop):
        self.Symbol = Symbol
        self.Quantity = Quantity
        self.Strategy = Strategy
        self.stop = stop

class OrdersManager:
    @staticmethod
    def placeMarketsAndStops(algorithm, target):
        
        if target.Quantity == 0:
            algorithm.Liquidate(target.Symbol)
        else:
            marketTicket = algorithm.MarketOrder(target.Symbol, target.Quantity)
            stopMarket = algorithm.StopMarketOrder(
                target.Symbol,
                -1*target.Quantity,
                marketTicket.AverageFillPrice + np.sign(-1*target.Quantity) * target.stop
            )