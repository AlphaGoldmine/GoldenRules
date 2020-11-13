import datetime
import pytz
import pandas as pd
from FedAnnouncementDates import dates

class EuroBust(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.openAt = datetime.time(15,40)
        self.closeAt = datetime.time(15,40)
        
        self.dateOffset = timedelta(days=3)
        self.entryDates = [x.date() for x in pd.to_datetime(dates)]

        self.tradingDays = []
        self.monthsNotToTrade = [0]

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "EURUSD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        insights = []
        
        dt = algorithm.Time
        
        if dt.date() in self.entryDates:
            start = dt.date() + self.dateOffset
            entry = dt.date()
            calender = algorithm.TradingCalendar.GetDaysByType(TradingDayType.BusinessDay, entry, start+timedelta(days=7))
            self.tradingDays = [i.Date.date() for i in calender]
        if not self.tradingDays: return insights

        # Europe/Berlin America/New_York
        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")

        dtAware = ny.localize(dt)#.astimezone(berlin)
        
        if dt.date() == self.tradingDays[0] and dtAware.time() == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Down)
            )
        elif dt.date() == self.tradingDays[-1] and dtAware.time() == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights