import pandas as pd
import datetime
import calendar
import numpy as np


class BuyTripleWitching(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        
        self.openAt = datetime.time(15,40)
        self.closeAt = datetime.time(15,40)
        
        self.monthsToTrade = [3,6,9,12]
        self.tradingDays = []

        self.dayOnWichCalendarCalculated = 0

    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "SPX500USD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []
        
        if dt.month not in self.monthsToTrade: return insights

        algorithm.Debug(self.getWeekOfMonth(dt))

        if dt.day != self.dayOnWichCalendarCalculated:
            if self.getWeekOfMonth(dt) == 3:
                if dt.weekday() == 0:
                    calendar = algorithm.TradingCalendar.GetDaysByType(
                        TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=4)
                        )
                    self.tradingDays = [i.Date.date() for i in calendar]
            
            self.dayOnWichCalendarCalculated = dt.day

            
        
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
    
    def getWeekOfMonth(self, dt):
        x = np.array(calendar.monthcalendar(dt.year, dt.month))
        return np.where(x==dt.day)[0][0] + 1