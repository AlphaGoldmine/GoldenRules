from QCImports import *
from datetime import timedelta
import pytz

class EuroBust(AlphaModel):
    def __init__(self, symbol, fedStatemtents, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.fedStatemtents = fedStatemtents
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (15,40)
        self.closeAt = (15,40)
        
        self.dateOffset = timedelta(days=3)

        self.tradingDays = []

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        # DEBUG ---------
        
        
        if dt.date() in self.fedStatemtents:
            start = dt.date() + self.dateOffset
            entry = dt.date()
            calender = algorithm.TradingCalendar.GetDaysByType(TradingDayType.BusinessDay, entry, start+timedelta(days=7))
            self.tradingDays = [i.Date.date() for i in calender]
        if not self.tradingDays: return insights

        ny = pytz.timezone("America/New_York")

        dtAware = ny.localize(dt)
        
        if dt.date() == self.tradingDays[0] and (dtAware.hour, dtAware.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Down)
            )
        elif dt.date() == self.tradingDays[-1] and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights