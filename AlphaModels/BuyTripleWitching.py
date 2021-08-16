from LoggingFramework import addTrade
from QCImports import *
from datetime import timedelta
from math import ceil
import pytz


class BuyTripleWitching(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.traded = lf.isTraded(self.Name)
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)

        self.openAt = (15, 40)
        self.closeAt = (15, 40)

        self.monthsToTrade = [3, 6, 9, 12]
        self.tradingDays = []

        self.dayOnWichCalendarCalculated = 0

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
                self.traded = addTrade(self.Name)
        # DEBUG ---------

        if dt.month not in self.monthsToTrade:
            return insights

        if dt.day != self.dayOnWichCalendarCalculated:
            if self.getWeekOfMonth(dt) == 3:
                if dt.weekday() == 0:
                    calendar = algorithm.TradingCalendar.GetDaysByType(
                        TradingDayType.BusinessDay,
                        dt.date(),
                        dt.date() + timedelta(days=4),
                    )
                    self.tradingDays = [i.Date.date() for i in calendar]

            self.dayOnWichCalendarCalculated = dt.day

        if not self.tradingDays:
            return insights

        if not self.traded:
            if dt.date() == self.tradingDays[0] and dt.hour >= self.openAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )

                self.traded = lf.addTrade(self.Name)

        else:
            if dt.date() == self.tradingDays[-1] and dt.hour >= self.closeAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                self.traded = lf.clearTrade(self.Name)
        return insights

    def getWeekOfMonth(self, dt):
        adjustedDom = dt.day + dt.replace(day=1).weekday()
        return int(ceil(adjustedDom / 7.0))
