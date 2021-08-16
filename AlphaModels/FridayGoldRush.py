from QCImports import *
import datetime
from datetime import timedelta


class FridayGoldRush(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.traded = lf.isTraded(self.Name)
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.marketIsTradable = False
        self.openAt = (15, 40)
        self.closeAt = (15, 40)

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

        # check if Thursday and Friday are business days otherwise do nothing
        if dt.weekday() == 3:
            calendar = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=1)
            )
            tradingDays = [i.Date for i in calendar]
            if len(tradingDays) >= 2:
                self.marketIsTradable = True
        if not self.marketIsTradable:
            return insights

        if not self.traded:
            if dt.weekday() == 3 and dt.hour >= self.openAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )

                self.traded = lf.addTrade(self.Name)
        else:
            if dt.weekday() == 4 and dt.hour >= self.closeAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                self.marketIsTradable = False
                self.traded = lf.clearTrade(self.Name)

        return insights
