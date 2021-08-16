from QCImports import *
from datetime import timedelta
import pytz


class InterestsOverWeekEnd(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (21, 47)
        self.closeAt = (21, 50)
        self.weekdays = [3, 0]

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            if not lf.isTraded(self.Name):
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )
                lf.addTrade(self.Name)
        # DEBUG ---------

        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")

        dtAware = ny.localize(dt).astimezone(berlin)

        if dt.weekday() not in self.weekdays:
            return insights
        if not lf.isTraded(self.Name):
            if dt.weekday() == 3 and dtAware.hour >= self.openAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )

                lf.addTrade(self.Name)
        else:
            if dt.weekday() == 0 and dtAware.hour >= self.closeAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                lf.clearTrade(self.Name)

        return insights
