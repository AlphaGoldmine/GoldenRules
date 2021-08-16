from QCImports import *
from datetime import timedelta
import datetime
import pytz


class WindowDressing(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.traded = lf.isTraded(self.Name)
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)

        self.openAt = (9, 30)
        self.closeAt = (15, 30)

        self.monthsNotToTrade = [7, 8, 9]
        self.daysToWaitAtTheMonthStart = 10
        self.getTradingDaysFlag = 0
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

        if dt.month != self.getTradingDaysFlag:
            if (
                dt.month not in self.monthsNotToTrade
                and dt.day >= self.daysToWaitAtTheMonthStart
            ):
                start = datetime.datetime(dt.year, dt.month, 26)
                calender = algorithm.TradingCalendar.GetDaysByType(
                    TradingDayType.BusinessDay, start, start + timedelta(days=10)
                )
                self.tradingDays = [i.Date.date() for i in calender]
                self.getTradingDaysFlag = dt.month

        if not self.tradingDays:
            return insights

        if not self.traded:
            if dt.month not in self.monthsNotToTrade:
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
