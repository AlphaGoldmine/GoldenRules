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
import datetime
from datetime import timedelta
class FridayGoldRush(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.marketIsTradable = False
        self.openAt = (15,40)
        self.closeAt = (15,40)
    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "XAUUSD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []
        
        insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        # check if Thursday and Friday are business days otherwise do nothing
        if dt.weekday() == 3:
            calendar = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=1)
                )
            tradingDays = [i.Date for i in calendar]
            
            if len(tradingDays) >= 2:
                self.marketIsTradable = True
        
        if not self.marketIsTradable: return insights

        if dt.weekday() == 3 and (dt.hour, dt.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.weekday() == 4 and (dt.hour, dt.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
            self.marketIsTradable = False

        return insights