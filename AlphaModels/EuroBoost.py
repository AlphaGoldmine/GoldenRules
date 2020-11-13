import datetime
import pytz
import pandas as pd
from FedAnnouncementDates import dates

class EuroBoost(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.openAt = datetime.time(15,40)
        self.closeAt = datetime.time(13,50)
        
        self.dateOffset = timedelta(days=6)
        self.entryDates = [x.date() - self.dateOffset for x in pd.to_datetime(dates)]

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

        # Europe/Berlin America/New_York
        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")

        dtAware = ny.localize(dt)#.astimezone(berlin)
        
        if dt.date() == self.tradingDays[len(self.tradingDays) - self.holdingPeriod]:
            if dtAware.time() == self.openAt:
                insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        elif dt.date() == self.tradingDays[-1] and dtAware.time() == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights