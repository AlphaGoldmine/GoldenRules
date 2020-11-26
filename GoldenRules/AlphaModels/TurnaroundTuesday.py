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
from QuantConnect.Algorithm.Framework import *
from QuantConnect.Algorithm.Framework.Alphas import *
QCAlgorithmFramework = QCAlgorithm
QCAlgorithmFrameworkBridge = QCAlgorithm

from datetime import timedelta
import pytz

class TurnaroundTuesday(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.marketIsTradable = False

        self.openAt = (16,30)
        self.closeAt = (10,30)

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "SPX500USD":
                self.symbol = added.Symbol
                self.sma = Sma(algorithm, self.symbol)
                break


    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []
        
        # check if Thursday and Friday are business days otherwise do nothing
        if dt.weekday() == 0:
            calendar = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=2)
                )
            tradingDays = [i.Date for i in calendar]
            
            if len(tradingDays) >= 2:
                self.marketIsTradable = True
        
        
        if not self.marketIsTradable: return insights
        if not self.sma.sma.IsReady: return insights

        ny = pytz.timezone("America/New_York")
        dtAware = ny.localize(dt)
        
        if dt.weekday() == 0 and (dtAware.hour, dtAware.minute) == self.openAt:
            if self.sma.tradingBelow:
                insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        elif dt.weekday() == 2 and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
            self.marketIsTradable = False

        return insights


class Sma:
    '''Contains data specific to a symbol required by this model'''
    def __init__(self, algorithm, symbol):
        self.algorithm = algorithm
        self.symbol = symbol
        self.sma = self.algorithm.SMA(str(self.symbol), 34, Resolution.Daily)
        # self.algorithm.SetWarmUp(timedelta(days=34))
        
    @property
    def tradingBelow(self):
        return self.algorithm.Securities[self.symbol].Close < self.sma.Current.Value