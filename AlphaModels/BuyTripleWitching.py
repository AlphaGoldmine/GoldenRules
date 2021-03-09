from QCImports import *
from datetime import timedelta
from math import ceil
import pytz


class BuyTripleWitching(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        
        self.openAt = (15,40)
        self.closeAt = (15,40)
        
        self.monthsToTrade = [3,6,9,12]
        self.tradingDays = []

        self.dayOnWichCalendarCalculated = 0

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        # DEBUG ---------
        
        if dt.month not in self.monthsToTrade: return insights



        if dt.day != self.dayOnWichCalendarCalculated:
            if self.getWeekOfMonth(dt) == 3:
                if dt.weekday() == 0:
                    calendar = algorithm.TradingCalendar.GetDaysByType(
                        TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=4)
                        )
                    self.tradingDays = [i.Date.date() for i in calendar]
            
            self.dayOnWichCalendarCalculated = dt.day

            
        
        if not self.tradingDays: return insights

        ny = pytz.timezone("America/New_York")
        dtAware = ny.localize(dt)

        if dt.date() == self.tradingDays[0] and (dtAware.hour, dtAware.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.date() == self.tradingDays[-1] and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
        return insights
    

    def getWeekOfMonth(self, dt):
        adjustedDom = dt.day + dt.replace(day=1).weekday()
        return int(ceil(adjustedDom/7.0))

