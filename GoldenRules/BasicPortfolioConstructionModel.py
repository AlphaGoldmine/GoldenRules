from clr import AddReference
AddReference("System")
AddReference("QuantConnect.Common")
AddReference("QuantConnect.Algorithm")
AddReference("QuantConnect.Indicators")
AddReference("QuantConnect.Algorithm.Framework")

from System import *
from QuantConnect import *
from QuantConnect.Algorithm import *
from QuantConnect.Indicators import *
from QuantConnect.Orders import *
from QuantConnect.Algorithm.Framework import *
from QuantConnect.Algorithm.Framework.Alphas import *
from QuantConnect.Algorithm.Framework.Portfolio import PortfolioConstructionModel
from math import floor
import numpy as np
from .LoggingFramework import TradingActivityLogger

class BasicPortfolioConstructionModel(PortfolioConstructionModel):
    def __init__(self, algorithm, positionRisk):
        self.algorithm = algorithm
        self.positionRisk = positionRisk
        self.ordersManager = OrdersManager(self.algorithm)
        
    def CreateTargets(self, algorithm, insights):
        tpv = self.algorithm.Portfolio.TotalPortfolioValue
        for insight in insights:

            direction = 1 if insight.Direction == InsightDirection.Up else -1 if insight.Direction == InsightDirection.Down else 0

            if not self.algorithm.backtest:
                TradingActivityLogger.pushInsights(algorithm, insight, direction)

            stop = self.algorithm.stopLosses[insight.SourceModel]
            qty = floor((self.positionRisk * tpv) / stop) * direction

            target = Target(insight.Symbol, qty, insight.SourceModel, stop)
            self.ordersManager.placeMarketsAndStops(target)

        return []

    
class Target:
    def __init__(self, symbol, quantity, alpha, stop):
        self.symbol = symbol
        self.quantity = quantity
        self.alpha = alpha
        self.stop = stop

class OrdersManager:
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def placeMarketsAndStops(self, target):
        
        if target.quantity == 0:
            # TODO #39 check for currentUnits of current position
            self.algorithm.Liquidate(target.symbol, f"#Liquidated#{target.alpha}")
        else:
            marketTicket = self.algorithm.MarketOrder(
                target.symbol,
                target.quantity,
                True,
                f"#Entry#{target.alpha}"
            )

            if marketTicket.Status == OrderStatus.Filled:
                stopPrice = marketTicket.AverageFillPrice + np.sign(-1*target.quantity) * target.stop
                
                stopMarket = self.algorithm.StopMarketOrder(
                    target.symbol,
                    -1*target.quantity,
                    stopPrice,
                    f"#StoppedOut#{target.alpha}"
                )

