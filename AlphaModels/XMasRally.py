from QCImports import *

from datetime import timedelta, date


class XMasRally(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (10, 0)
        self.closeAt = (15, 0)

        self.entryExit = []

        self.checkedY = 0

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

        if dt.month == 12:
            if self.checkedY != dt.year:
                entry = date(dt.year, 12, 15)
                exit = date(dt.year + 1, 1, 5)
                o = algorithm.TradingCalendar.GetDaysByType(
                    TradingDayType.BusinessDay, entry, entry + timedelta(10)
                )
                c = algorithm.TradingCalendar.GetDaysByType(
                    TradingDayType.BusinessDay, exit, exit + timedelta(5)
                )
                self.entryExit = [
                    [i.Date.date() for i in o][0],
                    [i.Date.date() for i in c][0],
                ]
                self.checkedY = dt.year

        if not self.entryExit:
            return insights

        if not lf.isTraded(self.Name):
            if (
                dt.date() in (self.entryExit[0], self.entryExit[0] + timedelta(1))
                and dt.hour >= self.openAt[0]
            ):
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )

                lf.addTrade(self.Name)

        else:
            if (
                dt.date() in (self.entryExit[1], self.entryExit[1] + timedelta(1))
                and dt.hour >= self.closeAt[0]
            ):
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                self.entryExit = []
                lf.clearTrade(self.Name)

        return insights
