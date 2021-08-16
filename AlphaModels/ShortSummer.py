from QCImports import *
from datetime import timedelta

import datetime
import pytz


class ShortSummer(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.traded = lf.isTraded(self.Name)
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)

        self.openAt = (9, 0)
        self.closeAt = (21, 40)

        self.monthsToTrade = [5, 6, 7, 8, 9]
        self.onceMonth = 0
        self.tradingDays = []

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            if not self.traded:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )
                self.traded = lf.addTrade(self.Name)
        # DEBUG ---------
        if dt.month not in self.monthsToTrade:
            return insights

        ny = pytz.timezone("America/New_York")
        berlin = pytz.timezone("Europe/Berlin")
        dtAware = ny.localize(dt).astimezone(berlin)

        if dt.month != self.onceMonth:
            start = datetime.datetime(dt.year, dt.month, 20)
            calender = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, start, start + timedelta(days=4)
            )
            self.tradingDays = [i.Date.date() for i in calender]
            self.onceMonth = dt.month

        if not self.traded:
            if dt.date() == self.tradingDays[0] and dtAware.hour >= self.openAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Down
                    )
                )

                self.traded = lf.addTrade(self.Name)
        else:
            if dt.date() == self.tradingDays[-1] and dtAware.hour >= self.closeAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                self.traded = lf.clearTrade(self.Name)

        return insights
