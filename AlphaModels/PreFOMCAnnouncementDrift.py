import datetime
import pytz
import pandas as pd
from FedAnnouncementDates import dates

class PreFOMCAnnouncementDrift(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.openAt = datetime.time(12)
        self.closeAt = datetime.time(14,10)
        
        self.exitDates = [x.date() for x in pd.to_datetime(dates)]
        self.entryDates = [date-timedelta(days=1) for date in self.exitDates]

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "SPX500USD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        insights = []
        
        dt = algorithm.Time

        # Europe/Berlin America/New_York
        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")

        dtAware = ny.localize(dt)
        
        if dt.date() in self.entryDates and dtAware.time() == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.date() in self.exitDates and dtAware.time() == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights