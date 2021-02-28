from QCImports import *
from datetime import timedelta
import pytz

class InterestsOverWeekEnd(AlphaModel):
    def __init__(self, symbol):
        self.Name = self.__class__.__name__
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (21,47)
        self.closeAt = (21,50)
        self.weekdays = [3,0]
    
    def Update(self, algorithm, data):
        insights = []
        dt = algorithm.Time

        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")

        dtAware = ny.localize(dt).astimezone(berlin)

        if dt.weekday() not in self.weekdays: return insights
        if dt.weekday() == 3 and (dtAware.hour, dtAware.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.weekday() == 0 and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights