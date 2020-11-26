from clr import AddReference
AddReference("System")
AddReference("QuantConnect.Common")
AddReference("QuantConnect.Algorithm")
AddReference("QuantConnect.Indicators")
AddReference("QuantConnect.Algorithm.Framework")

from System import *
from QuantConnect import *
from QuantConnect.Data import BaseData
from QuantConnect.Algorithm import *
from QuantConnect.Indicators import *
from QuantConnect.Algorithm.Framework import *
from QuantConnect.Algorithm.Framework.Alphas import *
QCAlgorithmFramework = QCAlgorithm
QCAlgorithmFrameworkBridge = QCAlgorithm
from datetime import timedelta

import datetime
import pytz

class ShortSuperstar(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        
        self.entryDay = None
        self.ptsAboveHigh = 20
    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "DE30EUR":
                self.symbol = added.Symbol
                self.symbolData = SymbolData(algorithm, added.Symbol, self.ptsAboveHigh)
                break
        

    def Update(self, algorithm, data):
        insights = []
        dt = algorithm.Time
        
        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")
        dtAware = ny.localize(dt).astimezone(berlin)
        
        if not self.symbolData.IsReady: return insights

        gap = self.symbolData.gap
        lastDailyBar = self.symbolData.dailyBarWindow[0]
        if gap and data[self.symbol].Close <= lastDailyBar.High:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Down)
            )
            self.entryDay = dt.day
        
        elif self.entryDay is not None and dt.day >= self.entryDay+1:
            if self.symbolData.openingPrice <= lastDailyBar.Open:
                insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
                )
                self.entryDay = None


        return insights



class SymbolData:
    '''Contains data specific to a symbol required by this model'''
    def __init__(self, algorithm, symbol, ptsAboveHigh):
        self.algorithm = algorithm
        self.symbol = symbol
        self.ptsAboveHigh = ptsAboveHigh

        self.dailyBarWindow = RollingWindow[BaseData](1)
        self.algorithm.Consolidate(self.symbol, Resolution.Daily, self.update)
        self.gap = False
        self.openingPrice = None
    
    def update(self, bar):
        self.dailyBarWindow.Add(bar)
        if bar.Time.hour == 8 and self.dailyBarWindow.IsReady:
            self.algorithm.Debug(f"TimeNow: {bar.Time}, DailyBarWindowTime: {self.dailyBarWindow[0].EndTime}")
            if bar.Close >= self.dailyBarWindow[0].High + self.ptsAboveHigh:
                self.gap = True
            self.openingPrice = bar.Open
        
        if bar.Time.hour == 21:
            self.gap = False
            self.openingPrice = None
    
    @property
    def IsReady(self):
        return self.dailyBarWindow.IsReady
    