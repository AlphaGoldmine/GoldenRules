from QCImports import *
import datetime
from datetime import timedelta


class FridayGoldRush(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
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
        if self.debug == "trade" or self.debug == "FridayGoldRush":
            if not lf.isTraded(self.Name):
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )
                lf.addTrade(self.Name)
            # if dt.minute % 2 == 0:
            else:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                lf.clearTrade(self.Name)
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

        if not lf.isTraded(self.Name):
            if dt.weekday() == 3 and dt.hour >= self.openAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Up
                    )
                )

                lf.addTrade(self.Name)
        else:
            if dt.weekday() == 4 and dt.hour >= self.closeAt[0]:
                insights.append(
                    Insight.Price(
                        self.symbol, self.predictionInterval, InsightDirection.Flat
                    )
                )
                self.marketIsTradable = False
                lf.clearTrade(self.Name)

        return insights
