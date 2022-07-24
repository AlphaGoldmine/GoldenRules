from QCImports import *

import datetime as dt
import pytz
from dateutil.parser import parse
from dateutil.relativedelta import relativedelta as rd

import pandas as pd
import math

from abc import abstractmethod

from FOMCMeatings import dates
import Config


class AlphaSettings:
    def __init__(self, algo) -> None:
        self.Name: str = ...
        self.Open: dt.time = ...
        self.Close: dt.time = ...
        self.Algo: QCAlgorithm = algo
        self.Symbol = ...
        self.Direction = InsightDirection.Flat
        self.Confidence: float = ...

        self._holdFromTo = []

        # Default Value, will be overriden by __initializeLoc
        self.locTz = self.Algo.TimeZone
        # Default Value, will be overriden by __initializeLoc
        self.locTime = self.Algo.Time

    @abstractmethod
    def scheduleAlpha(self, schedule: pd.DataFrame):
        ...

    @property
    def holdFromTo(self):
        return self._holdFromTo

    @holdFromTo.setter
    def holdFromTo(self, value):
        self._holdFromTo = value

    def emitEntryInsight(self):
        self.Algo.EmitInsights(
            [
                Insight.Price(
                    self.Symbol,
                    dt.timedelta(days=1),
                    self.Direction,
                    sourceModel=self.Name,
                    confidence=self.Confidence,
                )
            ]
        )
        Config.addTrade(self.Name)

    def emitExitInsight(self):
        if Config.isTraded(self.Name):
            self.Algo.EmitInsights(
                [
                    Insight.Price(
                        self.Symbol,
                        dt.timedelta(days=1),
                        InsightDirection.Flat,
                        sourceModel=self.Name,
                        confidence=self.Confidence,
                    )
                ]
            )
            Config.clearTrade(self.Name)

    def __initializeLoc(self):
        self.locTz = pytz.timezone(
            str(self.Algo.Securities[self.Symbol].Exchange.TimeZone)
        )
        # self.locTime = self.Algo.Securities[self.Symbol].Exchange.LocalTime
        self.locTime = self.Algo.Securities[self.Symbol].LocalTime

    def getFedStatements(self):
        # data = pd.DataFrame(json.loads(self.Download(url,{'apiKey':Config.apiKey}))["rows"])
        # data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        # self.fedStatemtents = list(data["datetime"])

        #### fed Statements HARDFIX
        return [parse(d).date() for d in dates]

    def getWeekOfMonth(self, dt):
        adjustedDom = dt.day + dt.replace(day=1).weekday()
        return int(math.ceil(adjustedDom / 7.0))

    def getNextMarketClose(self, dt):
        closeAt: dt = self.Algo.Securities[
            self.Symbol
        ].Exchange.Hours.GetNextMarketClose(dt, False)

        closeAt = (
            self.locTz.localize(closeAt)
            .astimezone(pytz.timezone(str(self.Algo.TimeZone)))
            .replace(tzinfo=None)
        )

        # self.Algo.Debug(
        #     f"{self.Name} -- {dt} -- {closeAt} -- {self.Close} -- {self.locTz}"
        # )

        return closeAt

    def getNextMarketOpen(self, dt):
        openAt: dt = self.Algo.Securities[self.Symbol].Exchange.Hours.GetNextMarketOpen(
            dt, False
        )

        # self.Algo.Debug(
        #     f"{self.Name} -- {self.locTime} -- {openAt} -- {self.Open} -- {self.locTz}"
        # )

        return (
            self.locTz.localize(openAt)
            .astimezone(pytz.timezone(str(self.Algo.TimeZone)))
            .replace(tzinfo=None)
        )

    def getHoldingPeriodRange(self, start: dt.date, end: dt.date, timAdj=20):
        self.__initializeLoc()
        # self.Algo.Debug(f"{self.Name} -- {self.locTime} -- {self.locTz}")
        openTrade = dt.datetime.combine(start, self.Open)
        # self.Algo.Debug(f"{self.Name} -- {openTrade} -- {None}")

        if self.Name in ["InterestsOverWeekEnd", "ShortSummer"]:
            openTrade = (
                self.locTz.localize(openTrade)
                .astimezone(pytz.timezone(str(self.Algo.TimeZone)))
                .replace(tzinfo=None)
            )

        # get Next Markt Open for given date plus time adjustment for propper execution
        # openTime = self.getNextMarketOpen(openTrade.date())
        # if openTrade < openTime:
        #     self.Algo.Debug(
        #         f"{self.Name} -- {self.locTime} -- {openTime} -- {openTrade} -- {self.locTz}"
        #     )
        #     openTrade = openTrade.replace(
        #         hour=openTime.hour, minute=openTime.minute
        #     ) + rd(minutes=timAdj)

        closeTrade = dt.datetime.combine(end, self.Close)

        if self.Name in ["InterestsOverWeekEnd", "ShortSummer"]:
            closeTrade = (
                self.locTz.localize(closeTrade)
                .astimezone(pytz.timezone(str(self.Algo.TimeZone)))
                .replace(tzinfo=None)
            )

        # get Next Markt Close for given date minus time adjustment for propper execution
        # closeTime = self.getNextMarketClose(closeTrade.date())
        # if closeTrade > closeTime:
        #     self.Algo.Debug(
        #         f"{self.Name} -- {self.locTime} -- {closeTime} -- {closeTrade} -- {self.locTz}"
        #     )
        #     closeTrade = closeTrade.replace(
        #         hour=closeTime.hour, minute=closeTime.minute
        #     ) - rd(minutes=timAdj)
        # self.Algo.Debug(f"{self.Name} -- {openTrade} -- {closeTrade}")
        return openTrade, closeTrade


class TurnaroundTuesday(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 30)
        self.Close = dt.time(10, 30)
        self.Algo = algo
        self.Symbol = self.Algo.SPX500USD
        self.Direction = InsightDirection.Up
        self.Confidence = 5

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for d in Schedule.index:
            try:
                if d.weekday() == 0:
                    holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=2))

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
                        Schedule.loc[
                            start.date(), (self.Name, "direction")
                        ] = self.Direction
                        self.holdFromTo.append((start, end))
            except (IndexError):
                pass

    def emitEntryInsight(self):
        if self.Algo.TTSMA.tradingBelow:
            super().emitEntryInsight()

    # def emitExitInsight(self):
    #     if self.Algo.Portfolio[self.Symbol].IsLong:
    #         super().emitExitInsight()


class FridayGoldRush(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Algo = algo
        self.Symbol = self.Algo.XAUUSD
        self.Direction = InsightDirection.Up
        self.Confidence = 4

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for d in Schedule.index:
            try:
                if d.weekday() == 3:
                    holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=1))

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
                        Schedule.loc[
                            start.date(), (self.Name, "direction")
                        ] = self.Direction
                        self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class InterestsOverWeekEnd(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(21, 47)
        self.Close = dt.time(21, 50)
        self.Algo = algo
        self.Symbol = self.Algo.DE10YBEUR
        self.Direction = InsightDirection.Up
        self.Confidence = 2

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for d in Schedule.index:
            try:
                if d.weekday() == 3:

                    end = d + rd(days=4)
                    o = Schedule.index.slice_indexer(d, d + rd(days=5))
                    c = Schedule.index.slice_indexer(end, end + rd(days=5))
                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[o][0], Schedule.index[c][0]
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
                    Schedule.loc[
                        start.date(), (self.Name, "direction")
                    ] = self.Direction
                    self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class ShortSummer(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(9, 0)
        self.Close = dt.time(21, 40)
        self.Algo = algo
        self.Symbol = self.Algo.DE30EUR
        self.Direction = InsightDirection.Down
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToTrade=[5, 6, 7, 8, 9]):

        for m in monthsToTrade:
            try:
                d = dt.date(self.Algo.Time.year, m, 20)
                holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=4))

                if len(Schedule.index[holdingPeriod]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][0],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
                    Schedule.loc[
                        start.date(), (self.Name, "direction")
                    ] = self.Direction
                    self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class EuroBoost(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(10, 0)
        self.Close = dt.time(13, 50)
        self.Algo = algo
        self.Symbol = self.Algo.EURUSD
        self.Direction = InsightDirection.Up
        self.Confidence = 2

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for f in self.getFedStatements():
            try:
                d = f - rd(days=1)
                # entryFix = 2
                holdingPeriod = Schedule.index.slice_indexer(d, f)

                # idx = len(Schedule.index[holdingPeriod]) - entryFix
                if len(Schedule.index[holdingPeriod]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][0],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
                    Schedule.loc[
                        start.date(), (self.Name, "direction")
                    ] = self.Direction
                    self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class EuroBust(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Algo = algo
        self.Symbol = self.Algo.EURUSD
        self.Direction = InsightDirection.Down
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for f in self.getFedStatements():
            try:
                holdingPeriod = Schedule.index.slice_indexer(f, f + rd(days=10))

                if len(Schedule.index[holdingPeriod]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][0],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
                    Schedule.loc[
                        start.date(), (self.Name, "direction")
                    ] = self.Direction
                    self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class PreFOMCAnnouncementDrift(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(12, 0)
        self.Close = dt.time(14, 10)
        self.Algo = algo
        self.Symbol = self.Algo.SPX500USD
        self.Direction = InsightDirection.Up
        self.Confidence = 5

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for f in self.getFedStatements():
            try:
                holdingPeriod = Schedule.index.slice_indexer(f - rd(days=1), f)

                if len(Schedule.index[holdingPeriod]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][0],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
                    Schedule.loc[
                        start.date(), (self.Name, "direction")
                    ] = self.Direction
                    self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class BuyTripleWitching(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Algo = algo
        self.Symbol = self.Algo.SPX500USD
        self.Direction = InsightDirection.Up
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToTrade=[3, 6, 9, 12]):
        for d in Schedule.index:
            try:
                if (
                    self.getWeekOfMonth(d) == 3
                    and d.weekday() == 0
                    and d.month in monthsToTrade
                ):
                    holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=4))

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
                        Schedule.loc[
                            start.date(), (self.Name, "direction")
                        ] = self.Direction
                        self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class WindowDressing(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(9, 30)
        self.Close = dt.time(15, 30)
        self.Algo = algo
        self.Symbol = self.Algo.SPX500USD
        self.Direction = InsightDirection.Up
        self.Confidence = 2

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsNotToTrade=[7, 8, 9]):
        dtIdx = pd.DatetimeIndex(Schedule.index)
        for m in set(dtIdx.month.unique()) - set(monthsNotToTrade):
            for y in dtIdx.year.unique():
                try:
                    start = dt.date(y, m, 26)
                    holdingPeriod = Schedule.index.slice_indexer(
                        start, start + rd(days=10)
                    )

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
                        Schedule.loc[
                            start.date(), (self.Name, "direction")
                        ] = self.Direction
                        self.holdFromTo.append((start, end))
                except (IndexError):
                    pass


class SellTripleWitching(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Symbol = self.Algo.US30USD
        self.Direction = InsightDirection.Down
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToTrade=[6, 9]):
        for d in Schedule.index:
            try:
                if (
                    self.getWeekOfMonth(d) == 3
                    and d.weekday() == 4
                    and d.month in monthsToTrade
                ):

                    end = dt.date(d.year, d.month, 24)
                    holdingPeriod = Schedule.index.slice_indexer(d, end)

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
                        Schedule.loc[
                            start.date(), (self.Name, "direction")
                        ] = self.Direction
                        self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class ShortSuperstar(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(8, 0)
        self.Close = dt.time(10, 30)
        self.Algo = algo
        self.Symbol = self.DE30EUR
        self.Direction = InsightDirection.Down
        self.Confidence = 0

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        self.Algo.Debug("Not Implemented Yet")
        # Ich warte drauf, dass der DAX-Future zur Eröffnung um 8 Uhr mindestens 20 Punkte
        # über dem Hoch des Vortages eröffnet. Wenn das der Fall ist, setze ich eine Stop-Sell
        # Order auf das Vortageshoch.
        # history = self.Algo.History(self.Symbol, 1)
        # self.Algo.Debug(self.Algo.Time)
        # self.Algo.Debug(history)
        # self.Algo.Debug(history["high"].values[0])
        # Am nächsten Tag setze ich ein Stop-Loss von 70 Punkten und halte die Position
        # solange bis entweder mein Stop-Loss ausgelöst wird oder es einen tieferen Eröffnungskurs
        # als am Vortag gibt.

    def emitEntryInsight(self):
        self.Algo.Debug("Not Implemented Yet")
        # history = self.Algo.History(self.Symbol, 1)
        # self.Algo.Debug(self.Algo.Time)
        # self.Algo.Debug(history)
        # self.Algo.Debug(history["high"].values[0])

        # ny = pytz.timezone(str(self.Algo.TimeZone))
        # check = ny.localize(self.Algo.Time).astimezone(self.locTz).replace(tzinfo=None)

        # if check.time() == dt.time(8, 0):

        #     if (
        #         self.Algo.Securities[self.Symbol].Close - history["high"].values[0]
        #         >= 20
        #     ):

        #         # self.Algo.StopMarketOrder(
        #         #     self.Symbol, 1, history["high"].values[0], f"#Entry#{self.Name}"
        #         # )

    def emitExitInsight(self):
        self.Algo.Debug("Not Implemented Yet")

        # self.Algo.EmitInsights(
        #     [
        #         Insight.Price(
        #             self.Symbol,
        #             dt.timedelta(days=1),
        #             self.Direction,
        #             sourceModel=self.Name,
        #         )
        #     ]
        # )


class ExhostingGaps:
    def __init__(self, algo: QCAlgorithm) -> None:
        self.Algo = algo
        self.LastHigh = RollingWindow[float](1)

    def update(self):
        pass


class TaxGameLONG(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(4, 0)
        self.Close = dt.time(9, 0)
        self.Algo = algo
        self.Symbol = self.Algo.EURUSD
        self.Direction = InsightDirection.Up
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToCheck=[11]):

        # if self.Algo.Time.month in monthsToCheck:
        for y in pd.DatetimeIndex(Schedule.index).year.unique():
            try:

                # start = dt.date(self.Algo.Time.year, 12, 23)
                # end = dt.date(self.Algo.Time.year, 12, 30)
                start = dt.date(y, 12, 23)
                end = dt.date(y, 12, 30)
                o = Schedule.index.slice_indexer(start, start + rd(days=10))
                c = Schedule.index.slice_indexer(end, end + rd(days=5))

                start, end = self.getHoldingPeriodRange(
                    Schedule.index[o][0], Schedule.index[c][0]
                )

                Schedule.loc[start.date(), (self.Name, "from")] = start
                Schedule.loc[start.date(), (self.Name, "to")] = end
                Schedule.loc[start.date(), (self.Name, "direction")] = self.Direction
                self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class TaxGameSHORT(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(6, 0)  # 2
        self.Close = dt.time(9, 0)
        self.Algo = algo
        self.Symbol = self.Algo.EURUSD
        self.Direction = InsightDirection.Down
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToCheck=[12]):

        # if self.Algo.Time.month in monthsToCheck:
        for y in pd.DatetimeIndex(Schedule.index).year.unique():
            try:

                # start = dt.date(self.Algo.Time.year+1, 1, 2)
                # end = dt.date(self.Algo.Time.year+1, 1, 17)
                start = dt.date(y + 1, 1, 2)  # 2
                end = dt.date(y + 1, 1, 17)  # 17
                o = Schedule.index.slice_indexer(start, start + rd(days=10))
                c = Schedule.index.slice_indexer(end, end + rd(days=5))

                start, end = self.getHoldingPeriodRange(
                    Schedule.index[o][0], Schedule.index[c][0]
                )

                Schedule.loc[start.date(), (self.Name, "from")] = start
                Schedule.loc[start.date(), (self.Name, "to")] = end
                Schedule.loc[start.date(), (self.Name, "direction")] = self.Direction
                self.holdFromTo.append((start, end))
            except (IndexError):
                pass


class XMasRally(AlphaSettings):
    def __init__(self, algo) -> None:
        super().__init__(algo)
        self.Name = self.__class__.__name__
        self.Open = dt.time(10, 0)
        self.Close = dt.time(15, 0)
        self.Algo = algo
        self.Symbol = self.Algo.SPX500USD
        self.Direction = InsightDirection.Up
        self.Confidence = 3

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToCheck=[11]):

        # if self.Algo.Time.month in monthsToCheck:
        for y in pd.DatetimeIndex(Schedule.index).year.unique():
            try:

                # start = dt.date(self.Algo.Time.year, 12, 15)
                start = dt.date(y, 12, 15)
                end = start + rd(days=21)
                o = Schedule.index.slice_indexer(start, start + rd(days=10))
                c = Schedule.index.slice_indexer(end, end + rd(days=5))

                start, end = self.getHoldingPeriodRange(
                    Schedule.index[o][0], Schedule.index[c][0]
                )

                Schedule.loc[start.date(), (self.Name, "from")] = start
                Schedule.loc[start.date(), (self.Name, "to")] = end
                Schedule.loc[start.date(), (self.Name, "direction")] = self.Direction
                self.holdFromTo.append((start, end))
            except (IndexError):
                pass

