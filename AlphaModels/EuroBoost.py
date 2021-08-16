from QCImports import *
from datetime import timedelta
import pytz


class EuroBoost(AlphaModel):
    def __init__(self, symbol, fedStatemtents, debug):
        self.Name = self.__class__.__name__
        self.traded = lf.isTraded(self.Name)
        self.debug = debug
        self.fedStatemtents = fedStatemtents
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (15, 40)
        self.closeAt = (13, 50)

        self.dateOffset = timedelta(days=6)
        self.entryDates = [x - self.dateOffset for x in self.fedStatemtents]

        self.holdingPeriod = 2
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

        if dt.date() in self.entryDates:
            exitDate = dt.date() + self.dateOffset
            calender = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), exitDate
            )
            self.tradingDays = [i.Date.date() for i in calender]
        if not self.tradingDays:
            return insights

        if not self.traded:
            if (
                dt.date()
                == self.tradingDays[len(self.tradingDays) - self.holdingPeriod]
            ):
                if dt.hour >= self.openAt[0]:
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
