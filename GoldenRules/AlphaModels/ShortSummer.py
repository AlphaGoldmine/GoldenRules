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

import datetime
import pytz

class ShortSummer(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        
        self.openAt = (9,0)
        self.closeAt = (21,40)

        self.monthsToTrade = [5,6,7,8,9]
        self.onceMonth = 0
        self.tradingDays = []
    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "DE30EUR":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        insights = []
        dt = algorithm.Time
        if dt.month not in self.monthsToTrade: return insights

        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")
        dtAware = ny.localize(dt).astimezone(berlin)


        if dt.month != self.onceMonth:
            start = datetime.datetime(dt.year, dt.month, 20)
            calender = algorithm.TradingCalendar.GetDaysByType(TradingDayType.BusinessDay, start, start+timedelta(days=4))
            self.tradingDays = [i.Date.date() for i in calender]
            self.onceMonth = dt.month
        
        
        if dt.date() == self.tradingDays[0] and (dtAware.hour, dtAware.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Down)
            )
        elif dt.date() == self.tradingDays[-1] and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights