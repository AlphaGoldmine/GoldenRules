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

class EuroBoost(AlphaModel):
    def __init__(self, fedStatemtents):
        self.Name = self.__class__.__name__
        self.fedStatemtents = fedStatemtents
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.openAt = (15,40)
        self.closeAt = (13,50)
        
        self.dateOffset = timedelta(days=6)
        self.entryDates = [x - self.dateOffset for x in self.fedStatemtents]

        self.holdingPeriod = 2
        self.tradingDays = []

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "EURUSD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        insights = []
        
        dt = algorithm.Time
        
        if dt.date() in self.entryDates:
            exitDate = dt.date() + self.dateOffset
            calender = algorithm.TradingCalendar.GetDaysByType(TradingDayType.BusinessDay, dt.date(), exitDate)
            self.tradingDays = [i.Date.date() for i in calender]
        if not self.tradingDays: return insights

        ny = pytz.timezone("America/New_York")

        dtAware = ny.localize(dt)
        
        if dt.date() == self.tradingDays[len(self.tradingDays) - self.holdingPeriod]:
            if (dtAware.hour, dtAware.minute) == self.openAt:
                insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        elif dt.date() == self.tradingDays[-1] and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights