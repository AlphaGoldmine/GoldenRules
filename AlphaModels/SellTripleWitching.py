import pandas as pd
import numpy as np
import calendar
import datetime
import pytz


class SellTripleWitching(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        
        self.openAt = datetime.time(15,30)
        self.closeAt = datetime.time(15,30)
        
        self.monthsToTrade = [6,9]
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
        

        if dt.day != self.dayOnWichCalendarCalculated:
            if self.getWeekOfMonth(dt) == 3:
                if dt.weekday() == 4:
                    exitDate = datetime.date(dt.year, dt.month, 24)
                    calender = algorithm.TradingCalendar.GetDaysByType(
                        TradingDayType.BusinessDay, dt.date(), exitDate
                    )
                    self.tradingDays = [i.Date.date() for i in calender]
            
            self.dayOnWichCalendarCalculated = dt.day

            
        
        if not self.tradingDays: return insights

        ny = pytz.timezone("America/New_York")
        dtAware = ny.localize(dt)

        if dt.date() == self.tradingDays[0] and dtAware.time() == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Down)
            )
        elif dt.date() == self.tradingDays[-1] and dtAware.time() == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
        return insights
    
    def getWeekOfMonth(self, dt):
        x = np.array(calendar.monthcalendar(dt.year, dt.month))
        return np.where(x==dt.day)[0][0] + 1