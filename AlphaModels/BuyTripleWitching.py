import pandas as pd
import datetime

from math import ceil

class BuyTripleWitching(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        
        self.openAt = datetime.time(15,40)
        self.closeAt = datetime.time(15,40)
        
        self.monthsToTrade = [3,6,9,12]
        self.tradingDays = []

    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "SPX500USD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []
        
        if dt.month not in self.monthsToTrade: return insights

        # check if Thursday and Friday are business days otherwise do nothing
        if self.weekOfMonth(dt) == 3:
            if dt.weekday() == 0:
                calendar = algorithm.TradingCalendar.GetDaysByType(
                    TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=4)
                    )
            self.tradingDays = [i.Date for i in calendar]
            
        
        if not self.tradingDays: return insights

        if dt.date() == self.tradingDays[0] and dt.time() == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.date() == self.tradingDays[-1] and dt.time() == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
        return insights
    
    def weekOfMonth(self, dt):
        """ Returns the week of the month for the specified date.
        """
    
        firstDay = dt.replace(day=1)
    
        dom = dt.day
        adjustedDom = dom + firstDay.weekday()
    
        return int(ceil(adjustedDom/7.0))