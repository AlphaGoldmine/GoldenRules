# import requests
# import json
# import pandas as pd
# import datetime
# from dateutil.parser import parse

# # from apiSecrets import apiKey
# # from LoggingFramework import Utility, Config

# url = "https://api-fxpractice.oanda.com/v3"
# accUrl = f"{url}/accounts"
# # oandaTocken = "Bearer YOUR_OANDA_ACCESS_TOKEN"
# oandaTocken = "Bearer YOUR_OANDA_ACCESS_TOKEN"


# header = {
#     "Authorization": oandaTocken,
#     "Content-Type": "application/json",
# }

# payload = {}

# accId = requests.get(accUrl, headers=header).json()["accounts"][0]["id"]

# openTradesHeader = {
#     "Authorization": oandaTocken,
#     "accountID": accId,
#     "Accept-Datetime-Format": "RFC3339",
# }

# oPosUrl = f"{accUrl}/{accId}/openTrades"
# openPositions = requests.get(oPosUrl, headers=openTradesHeader)


# # for trade in openPositions.json()["trades"]:
# #     print(json.dumps(trade, indent=2))

# # orderID = 11589
# # tradeUrl = f"{accUrl}/{accId}/trades/{orderID}"
# # trade = requests.get(tradeUrl, headers=openTradesHeader).json()

# # print(json.dumps(trade, indent=2))

# # order = f"{accUrl}/{accId}/orders/{orderID}"
# # trade = requests.get(order, headers=openTradesHeader).json()
# # # print(json.dumps(trade, indent=2))


# order = 14525
# tradesUrl = f"{accUrl}/{accId}/trades/{order}"
# transactionUrl = f"{accUrl}/{accId}/transactions/{order}"
# trade = requests.get(tradesUrl, headers=openTradesHeader).json()

# # print(json.dumps(trade, indent=2))


# # print(parse(trade["openTime"]).replace(tzinfo=None))

# # print(list(map(int, ["123", "2"])))


# # def getOpenTradesDB():
# #     headers = {
# #         "apiKey": apiKey,
# #         # "Content-Type": "json"
# #     }
# #     return requests.get(Config.getTradebookUrl, headers=headers).json()

# # for v in getOpenTradesDB():
# #     print(v)

# """     "closeTime": "2020-12-04T17:10:01.944775572Z",
#     "averageClosePrice": "1833.454" """

# apiKey = "YOUR_ALPHAGOLDMINE_API_KEY"
# apiUrl = "api.alphagoldmine.com/api"
# # apiUrl = "http://dev.api.alphagoldmine.com/api"
# # cbstatementsUrl = f"https://{apiUrl}/market/alternative/cbstatements"

# # a = requests.get(cbstatementsUrl,headers={'apiKey':apiKey})
# # data = pd.DataFrame(a.json()["rows"])
# # data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
# # fedStatemtents = list(data["datetime"])

# dates = [
#     "16-Jun-21 10:10:10",
#     # "28-Jul-21",
#     # "22-Sep-21",
#     # "3-Nov-21",
#     # "15-Dec-21",
# ]

# dates = [parse(d) for d in dates]
# # print(dates)

# dt = dates[0]

# import pytz

# print(dt.hour, dt.minute)

# ny = pytz.timezone("America/New_York")
# berlin = pytz.timezone("Europe/Berlin")
# dtAware = ny.localize(dt).astimezone(berlin)
# print(dtAware.hour, dtAware.minute)


# # import imp
# # a, b, c = imp.find_module("AlphaModels")
# # a, b, c = imp.find_module("Algorithm.Python")
# # AlphaModels = imp.load_module("AlphaModels",a,b,c)
# # AlphaModels
# # print(AlphaModels)


# def asd():
#     print("hallo")


# l = [
#     1,
#     2,
#     3,
#     4,
#     5,
# ]


# import os


# dic = {"asd": 2}


# def alpha(dic):
#     print(dic)


# class Dic:
#     def __init__(self, dic) -> None:
#         self.dic = dic

#     def __repr__(self) -> str:
#         return "%s(%r)" % (self.__class__, self.__dict__)


# class other:
#     def __init__(self, dic) -> None:
#         self.dic = dic

#     def __repr__(self) -> str:
#         return "%s(%r)" % (self.__class__, self.__dict__)


from abc import ABC, abstractmethod
import os, sys
from enum import Enum
from typing import Dict
from dateutil.relativedelta import relativedelta as rd
import numpy as np
import math
import pandas as pd
import datetime as dt
import pytz
from dateutil.parser import parse


class Config:
    strats = [
        "TurnaroundTuesday",
        "FridayGoldRush",
        "InterestsOverWeekEnd",
        "ShortSummer",
        "EuroBoost",
        "EuroBust",
        "PreFOMCAnnouncementDrift",
        "BuyTripleWitching",
        "WindowDressing",
        "SellTripleWitching",
        # "ShortSuperstar",
        "TaxGameLONG",
        "TaxGameSHORT",
        "XMasRally",
    ]

    AlphasInUse = "/home/xetra/AlphaGoldmine/GoldenRules/dev"
    cbstatementsUrl = ""


class DatetimeWrapper:
    def __init__(self, dtObj) -> None:
        self.Date = dtObj


class QCAlgorithm:
    DE30EUR = "DE30EUR"
    DE10YBEUR = "DE10YBEUR"
    SPX500USD = "SPX500USD"
    US30USD = "US30USD"
    XAUUSD = "XAUUSD"
    EURUSD = "EURUSD"

    class tc:
        def GetTradingDays(self, f, t):
            dates = pd.bdate_range(start=f, end=t, freq="B")
            return [DatetimeWrapper(d) for d in dates]

    TradingCalendar = tc()
    Time = dt.datetime.now()
    TimeZone = pytz.timezone("America/New_York")

    class Exchange:
        def __init__(self, TimeZone) -> None:
            class hours:
                @abstractmethod
                def GetNextMarketClose(locTime, _):
                    return locTime.replace(hour=11, minute=11)

                @abstractmethod
                def GetNextMarketOpen(locTime, _):
                    return locTime.replace(hour=22, minute=22)

            self.TimeZone = TimeZone
            self.LocalTime = (
                self.TimeZone.localize(dt.datetime.now())
                .astimezone(QCAlgorithm.TimeZone)
                .replace(tzinfo=None)
            )
            self.Hours = hours

    class Security:
        def __init__(self, tz) -> None:
            self.Exchange: QCAlgorithm.Exchange = QCAlgorithm.Exchange(tz)

    def __init__(self) -> None:
        self.Securities: Dict[str, self.Security] = {
            self.DE30EUR: self.Security(symbolTZ[self.DE30EUR]),
            self.DE10YBEUR: self.Security(symbolTZ[self.DE10YBEUR]),
            self.SPX500USD: self.Security(symbolTZ[self.SPX500USD]),
            self.US30USD: self.Security(symbolTZ[self.US30USD]),
            self.XAUUSD: self.Security(symbolTZ[self.XAUUSD]),
            self.EURUSD: self.Security(symbolTZ[self.EURUSD]),
        }

    def Debug(self, msg):
        print(f"{self.Time} DEBUG: {msg}")


class TradingCalendar:
    def __init__(
        self,
        algo: QCAlgorithm,
        path=os.path.join(Config.AlphasInUse, "TradingCalendar.h5"),
        t_1=1,
        t1=24,
    ) -> None:

        self.Algo = algo
        self.path = path
        self.alphas = Config.strats

        self.t0 = self.Algo.Time
        self.t1 = self.t0 + rd(months=t1)
        self.t_1 = self.t0 - rd(months=t_1)
        self.Schedule: pd.DataFrame = self.initializeSchedule()
        self.count = {}

    def initializeSchedule(self):
        calendar = self.Algo.TradingCalendar.GetTradingDays(self.t_1, self.t1)
        rIdx = pd.Index([i.Date.date() for i in calendar])
        cIdx = pd.MultiIndex.from_product([self.alphas, ["from", "to"]])
        schedule = pd.DataFrame(index=rIdx, columns=cIdx)
        self.Algo.Debug(
            f"Schedule initialized from {self.t_1.date()} to {self.t1.date()}"
        )
        return schedule

    def scheduleAlphas(self):
        for alpha in self.alphas:
            instance: AlphaSettings = globals()[alpha](self.Algo)
            instance.scheduleAlpha(self.Schedule)

    def saveSchedule(self):
        self.Schedule.to_hdf(self.path, "cal")

    def loadSchedule(self):
        return pd.read_hdf(self.path, "cal")

    def getScheduledAlpha(self, alpha):
        return self.Schedule[alpha].dropna()


# def getWeekOfMonth(dt):
#     adjustedDom = dt.day + dt.replace(day=1).weekday()
#     return int(math.ceil(adjustedDom / 7.0))


################################################
# bDays = pd.bdate_range(
#     dt.datetime.now() - rd(months=1), dt.datetime.now() + rd(months=6), freq="B"
# )
# bDays = pd.Index(bDays)


class AlphaSettings:
    def __init__(self, algo) -> None:
        self.Name: str = ...
        self.Open: dt.time = ...
        self.Close: dt.time = ...
        self.Symbol = ...
        self.Algo: QCAlgorithm = algo

        # Default Value, will be overriden by __initializeLoc
        self.locTz = self.Algo.TimeZone
        # Default Value, will be overriden by __initializeLoc
        self.locTime = self.Algo.Time

    @abstractmethod
    def scheduleAlpha(self, schedule: pd.DataFrame):
        ...

    def __initializeLoc(self):
        self.locTz = self.Algo.Securities[self.Symbol].Exchange.TimeZone
        self.locTime = self.Algo.Securities[self.Symbol].Exchange.LocalTime

    def getFedStatements(self, url=Config.cbstatementsUrl):
        # data = pd.DataFrame(json.loads(self.Download(url,{'apiKey':Config.apiKey}))["rows"])
        # data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        # self.fedStatemtents = list(data["datetime"])

        #### fed Statements HARDFIX
        dates = [
            "16-Jun-21",
            "28-Jul-21",
            "22-Sep-21",
            "3-Nov-21",
            "15-Dec-21",
            "26-Jan-22",
            "16-Mar-22",
            "4-May-22",
            "15-Jun-22",
            "27-Jul-22",
            "21-Sep-22",
            "2-Nov-22",
            "14-Dec-22",
        ]
        return [parse(d).date() for d in dates]

    def getWeekOfMonth(self, dt):
        adjustedDom = dt.day + dt.replace(day=1).weekday()
        return int(math.ceil(adjustedDom / 7.0))

    def getNextMarketClose(self):
        closeAt: dt = self.Algo.Securities[
            self.Symbol
        ].Exchange.Hours.GetNextMarketClose(self.locTime, False)
        return (
            self.locTz.localize(closeAt)
            .astimezone(self.Algo.TimeZone)
            .replace(tzinfo=None)
        )

    def getNextMarketOpen(self):
        openAt: dt = self.Algo.Securities[self.Symbol].Exchange.Hours.GetNextMarketOpen(
            self.locTime, False
        )
        return (
            self.locTz.localize(openAt)
            .astimezone(self.Algo.TimeZone)
            .replace(tzinfo=None)
        )

    def getHoldingPeriodRange(self, start: dt.date, end: dt.date, timAdj=10):
        self.__initializeLoc()
        openTrade = dt.datetime.combine(start, self.Open)

        if isinstance(self, (InterestsOverWeekEnd, ShortSummer)):
            self.locTz.localize(openTrade).astimezone(self.Algo.TimeZone).replace(
                tzinfo=None
            )

        # get Next Markt Open for given date plus time adjustment for propper execution
        openTime = self.getNextMarketOpen()
        if openTrade < openTime:
            openTrade = openTrade.replace(
                hour=openTime.hour, minute=openTime.minute
            ) + rd(minutes=timAdj)

        closeTrade = dt.datetime.combine(end, self.Close)

        if isinstance(self, (InterestsOverWeekEnd, ShortSummer)):
            self.locTz.localize(closeTrade).astimezone(self.Algo.TimeZone).replace(
                tzinfo=None
            )

        # get Next Markt Close for given date minus time adjustment for propper execution
        closeTime = self.getNextMarketClose()
        if closeTrade > closeTime:
            closeTrade = closeTrade.replace(
                hour=closeTime.hour, minute=closeTime.minute
            ) - rd(minutes=timAdj)

        return openTrade, closeTrade


class TurnaroundTuesday(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 30)
        self.Close = dt.time(10, 30)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class FridayGoldRush(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for d in Schedule.index:
            try:
                if d.weekday() == 3:
                    holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=4))

                    if len(Schedule.index[holdingPeriod]) > 1:

                        start, end = self.getHoldingPeriodRange(
                            Schedule.index[holdingPeriod][0],
                            Schedule.index[holdingPeriod][-1],
                        )

                        Schedule.loc[start.date(), (self.Name, "from")] = start
                        Schedule.loc[start.date(), (self.Name, "to")] = end
            except:
                pass


class InterestsOverWeekEnd(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(21, 47)
        self.Close = dt.time(21, 50)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class ShortSummer(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(9, 0)
        self.Close = dt.time(21, 40)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToTrade=[5, 6, 7, 8, 9]):

        for m in monthsToTrade:
            try:
                d = dt.datetime(self.Algo.Time.year, m, 20)
                holdingPeriod = Schedule.index.slice_indexer(d, d + rd(days=4))

                if len(Schedule.index[holdingPeriod]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][0],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
            except:
                pass


class EuroBoost(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(13, 50)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        for f in self.getFedStatements():
            try:
                d = f - rd(days=6)
                entryFix = 2
                holdingPeriod = Schedule.index.slice_indexer(d, f)

                idx = len(Schedule.index[holdingPeriod]) - entryFix
                if len(Schedule.index[holdingPeriod][idx:]) > 1:

                    start, end = self.getHoldingPeriodRange(
                        Schedule.index[holdingPeriod][idx],
                        Schedule.index[holdingPeriod][-1],
                    )

                    Schedule.loc[start.date(), (self.Name, "from")] = start
                    Schedule.loc[start.date(), (self.Name, "to")] = end
            except:
                pass


class EuroBust(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class PreFOMCAnnouncementDrift(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(12, 0)
        self.Close = dt.time(14, 10)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class BuyTripleWitching(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class WindowDressing(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(9, 30)
        self.Close = dt.time(15, 30)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
                except (IndexError):
                    pass


class SellTripleWitching(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 40)
        self.Close = dt.time(15, 40)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class ShortSuperstar(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(15, 30)
        self.Close = dt.time(10, 30)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

    def scheduleAlpha(self, Schedule: pd.DataFrame):
        pass


class TaxGameLONG(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(2, 0)
        self.Close = dt.time(9, 0)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class TaxGameSHORT(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(2, 0)
        self.Close = dt.time(9, 0)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

    def scheduleAlpha(self, Schedule: pd.DataFrame, monthsToCheck=[12]):

        # if self.Algo.Time.month in monthsToCheck:
        for y in pd.DatetimeIndex(Schedule.index).year.unique():
            try:

                # start = dt.date(self.Algo.Time.year+1, 1, 2)
                # end = dt.date(self.Algo.Time.year+1, 1, 17)
                start = dt.date(y + 1, 1, 2)
                end = dt.date(y + 1, 1, 17)
                o = Schedule.index.slice_indexer(start, start + rd(days=10))
                c = Schedule.index.slice_indexer(end, end + rd(days=5))

                start, end = self.getHoldingPeriodRange(
                    Schedule.index[o][0], Schedule.index[c][0]
                )

                Schedule.loc[start.date(), (self.Name, "from")] = start
                Schedule.loc[start.date(), (self.Name, "to")] = end
            except:
                pass


class XMasRally(AlphaSettings):
    def __init__(self, algo) -> None:
        self.Name = self.__class__.__name__
        self.Open = dt.time(10, 0)
        self.Close = dt.time(15, 0)
        self.Symbol = alphaSymbols[self.Name]
        self.Algo = algo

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
            except:
                pass


class self:
    DE30EUR = "DE30EUR"
    DE10YBEUR = "DE10YBEUR"
    SPX500USD = "SPX500USD"
    US30USD = "US30USD"
    XAUUSD = "XAUUSD"
    EURUSD = "EURUSD"


class Alphas(Enum):
    TurnaroundTuesday = "TurnaroundTuesday"
    FridayGoldRush = "FridayGoldRush"
    InterestsOverWeekEnd = "InterestsOverWeekEnd"
    ShortSummer = "ShortSummer"
    EuroBoost = "EuroBoost"
    EuroBust = "EuroBust"
    PreFOMCAnnouncementDrift = "PreFOMCAnnouncementDrift"
    BuyTripleWitching = "BuyTripleWitching"
    WindowDressing = "WindowDressing"
    SellTripleWitching = "SellTripleWitching"
    ShortSuperstar = "ShortSuperstar"
    TaxGameLONG = "TaxGameLONG"
    TaxGameSHORT = "TaxGameSHORT"
    XMasRally = "XMasRally"


alphaSymbols = {
    Alphas.TurnaroundTuesday.name: self.SPX500USD,
    Alphas.FridayGoldRush.name: self.XAUUSD,
    Alphas.InterestsOverWeekEnd.name: self.DE10YBEUR,
    Alphas.ShortSummer.name: self.DE30EUR,
    Alphas.EuroBoost.name: self.EURUSD,
    Alphas.EuroBust.name: self.EURUSD,
    Alphas.PreFOMCAnnouncementDrift.name: self.SPX500USD,
    Alphas.BuyTripleWitching.name: self.SPX500USD,
    Alphas.WindowDressing.name: self.SPX500USD,
    Alphas.SellTripleWitching.name: self.US30USD,
    # Alphas.ShortSuperstar.name:self.DE30EUR,
    Alphas.TaxGameLONG.name: self.EURUSD,
    Alphas.TaxGameSHORT.name: self.EURUSD,
    Alphas.XMasRally.name: self.SPX500USD,
}


symbolTZ = {
    self.DE30EUR: pytz.timezone(
        "Europe/Berlin"
    ),  # self.Securities[self.DE30EUR].Exchange.TimeZone,
    self.DE10YBEUR: pytz.timezone(
        "Europe/Berlin"
    ),  # self.Securities[self.DE10YBEUR].Exchange.TimeZone,
    self.SPX500USD: pytz.timezone(
        "America/Chicago"
    ),  # self.Securities[self.SPX500USD].Exchange.TimeZone,
    self.US30USD: pytz.timezone(
        "America/Chicago"
    ),  # self.Securities[self.US30USD].Exchange.TimeZone,
    self.XAUUSD: pytz.timezone(
        "UTC"
    ),  # self.Securities[self.XAUUSD].Exchange.TimeZone,
    self.EURUSD: pytz.timezone(
        "America/New_York"
    ),  # self.Securities[self.EURUSD].Exchange.TimeZone,
}


# def locToNewYorkTZ(symbol, t):
#     return symbolTZ[symbol].localize(t).astimezone(pytz.timezone("America/New_York"))


# alphasTime = {
#     Alphas.TurnaroundTuesday: {"open": dt.time(15, 30), "close": dt.time(10, 30)},
#     Alphas.FridayGoldRush: {"open": dt.time(15, 40), "close": dt.time(15, 40)},
#     Alphas.InterestsOverWeekEnd: {
#         "open": dt.time(21, 47),  # locToNewYorkTZ(
#         #     alphaSymbols[Alphas.InterestsOverWeekEnd], dt.time(21, 47)
#         # ),
#         "close": dt.time(21, 50),  # locToNewYorkTZ(
#         #     alphaSymbols[Alphas.InterestsOverWeekEnd], dt.time(21, 50)
#         # ),
#     },
#     Alphas.ShortSummer: {
#         "open": dt.time(
#             9, 0
#         ),  # locToNewYorkTZ(alphaSymbols[Alphas.ShortSummer], dt.time(9, 0)),
#         "close": dt.time(
#             21, 40
#         ),  # locToNewYorkTZ(alphaSymbols[Alphas.ShortSummer], dt.time(21, 40)),
#     },
#     Alphas.EuroBoost: {"open": dt.time(15, 40), "close": dt.time(13, 50)},
#     Alphas.EuroBust: {"open": dt.time(15, 40), "close": dt.time(15, 40)},
#     Alphas.PreFOMCAnnouncementDrift: {"open": dt.time(12, 0), "close": dt.time(14, 10)},
#     Alphas.BuyTripleWitching: {"open": dt.time(15, 40), "close": dt.time(15, 40)},
#     Alphas.WindowDressing: {"open": dt.time(9, 30), "close": dt.time(15, 30)},
#     Alphas.SellTripleWitching: {"open": dt.time(15, 40), "close": dt.time(15, 40)},
#     # Alphas.ShortSuperstar: {},
#     Alphas.TaxGameLONG: {"open": dt.time(2, 0), "close": dt.time(9, 0)},
#     Alphas.TaxGameSHORT: {"open": dt.time(2, 0), "close": dt.time(9, 0)},
#     Alphas.XMasRally: {"open": dt.time(10, 0), "close": dt.time(15, 0)},
# }


# def getDT(d, alpha):
#     return d.replace(
#         hour=alphasTime[alpha]["close"].hour, minute=alphasTime[alpha]["close"].minute,
#     )


# cols = pd.MultiIndex.from_product([[a.name for a in Alphas], ["from", "to"]])
# days = pd.bdate_range(bDays[0], bDays[-1], freq="1min")
# schedule = pd.DataFrame(
#     index=pd.bdate_range(start=bDays[0], end=bDays[-1], freq="B",), columns=cols
# )


# def getHoldingPeriodRange(start, end, alpha):
#     openTrade = start.replace(
#         hour=alphasTime[alpha]["open"].hour, minute=alphasTime[alpha]["open"].minute,
#     )

#     OPEN_TIME = dt.datetime(openTrade.year, openTrade.month, openTrade.day, 22, 22)
#     if openTrade < OPEN_TIME:
#         openTrade = openTrade.replace(hour=OPEN_TIME.hour, minute=OPEN_TIME.minute)

#     closeTrade = end.replace(
#         hour=alphasTime[alpha]["close"].hour, minute=alphasTime[alpha]["close"].minute,
#     )

#     CLOSE_TIME = dt.datetime(openTrade.year, openTrade.month, openTrade.day, 11, 11)
#     if closeTrade > CLOSE_TIME:
#         closeTrade = closeTrade.replace(hour=CLOSE_TIME.hour, minute=CLOSE_TIME.minute)

#     return openTrade, closeTrade


# count = {}

# for d in bDays:

#     # TurnaroundTuesday
#     if d.weekday() == 0:
#         alpha = Alphas.TurnaroundTuesday
#         holdingPeriod = bDays.slice_indexer(d, d + rd(days=2))
#         if len(bDays[holdingPeriod]) > 1:

#             start, end = getHoldingPeriodRange(
#                 bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#             )

#             schedule.loc[start.date(), (alpha, "from")] = start
#             schedule.loc[start.date(), (alpha, "to")] = end

#             if alpha.name not in count:
#                 count[alpha.name] = 0
#             count[alpha.name] += 1

#     # FridayGoldrush
#     if d.weekday() == 3:
#         alpha = Alphas.FridayGoldRush
#         holdingPeriod = bDays.slice_indexer(d, d + rd(days=4))

#         if len(bDays[holdingPeriod]) > 1:

#             start, end = getHoldingPeriodRange(
#                 bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha,
#             )

#             schedule.loc[start.date(), (alpha, "from")] = start
#             schedule.loc[start.date(), (alpha, "to")] = end

#             if alpha.name not in count:
#                 count[alpha.name] = 0
#             count[alpha.name] += 1

#     # InterestsOverWeekEnd
#     if d.weekday() == 3:
#         alpha = Alphas.InterestsOverWeekEnd
#         holdingPeriod = bDays.slice_indexer(d, d + rd(days=2))

#         if len(bDays[holdingPeriod]) > 1:

#             start, end = getHoldingPeriodRange(
#                 bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha,
#             )

#             schedule.loc[start.date(), (alpha, "from")] = start
#             schedule.loc[start.date(), (alpha, "to")] = end

#             if alpha.name not in count:
#                 count[alpha.name] = 0
#             count[alpha.name] += 1

#     # BuyTripleWitching
#     monthsToTrade = [3, 6, 9, 12]
#     if getWeekOfMonth(d) == 3 and d.weekday() == 0 and d.month in monthsToTrade:
#         alpha = Alphas.BuyTripleWitching
#         holdingPeriod = bDays.slice_indexer(d, d + rd(days=4))

#         if len(bDays[holdingPeriod]) > 1:

#             start, end = getHoldingPeriodRange(
#                 bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#             )

#             schedule.loc[start.date(), (alpha, "from")] = start
#             schedule.loc[start.date(), (alpha, "to")] = end

#             if alpha.name not in count:
#                 count[alpha.name] = 0
#             count[alpha.name] += 1

#     # SellTripleWitching
#     monthsToTrade = [6, 9]
#     if getWeekOfMonth(d) == 3 and d.weekday() == 4 and d.month in monthsToTrade:
#         alpha = Alphas.WindowDressing
#         end = dt.datetime(d.year, d.month, 24)
#         holdingPeriod = bDays.slice_indexer(d, end)

#         if len(bDays[holdingPeriod]) > 1:

#             start, end = getHoldingPeriodRange(
#                 bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#             )

#             schedule.loc[start.date(), (alpha, "from")] = start
#             schedule.loc[start.date(), (alpha, "to")] = end

#             if alpha.name not in count:
#                 count[alpha.name] = 0
#             count[alpha.name] += 1


# # ShortSummer
# monthsToTrade = [5, 6, 7, 8, 9]
# for m in monthsToTrade:
#     alpha = Alphas.ShortSummer
#     d = dt.datetime(dt.datetime.now().year, m, 20)
#     holdingPeriod = bDays.slice_indexer(d, d + rd(days=4))

#     if len(bDays[holdingPeriod]) > 1:

#         start, end = getHoldingPeriodRange(
#             bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#         )

#         schedule.loc[start.date(), (alpha, "from")] = start
#         schedule.loc[start.date(), (alpha, "to")] = end

#         if alpha.name not in count:
#             count[alpha.name] = 0
#         count[alpha.name] += 1


# def getFedStatements():
#     dates = ["16-Jun-21", "28-Jul-21", "22-Sep-21", "3-Nov-21", "15-Dec-21"]
#     return [parse(d).date() for d in dates]


# # EuroBoost
# fed = getFedStatements()
# alpha = Alphas.EuroBoost
# for f in fed:
#     d = f - rd(days=6)
#     entryFix = 2
#     holdingPeriod = bDays.slice_indexer(d, f)

#     idx = len(bDays[holdingPeriod]) - entryFix
#     if len(bDays[holdingPeriod][idx:]) > 1:

#         start, end = getHoldingPeriodRange(
#             bDays[holdingPeriod][idx], bDays[holdingPeriod][-1], alpha
#         )

#         schedule.loc[start.date(), (alpha, "from")] = start
#         schedule.loc[start.date(), (alpha, "to")] = end

#         if alpha.name not in count:
#             count[alpha.name] = 0
#         count[alpha.name] += 1

# # EuroBust
# alpha = Alphas.EuroBust
# for f in fed:
#     holdingPeriod = bDays.slice_indexer(f, f + rd(days=10))

#     if len(bDays[holdingPeriod]) > 1:

#         start, end = getHoldingPeriodRange(
#             bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#         )

#         schedule.loc[start.date(), (alpha, "from")] = start
#         schedule.loc[start.date(), (alpha, "to")] = end

#         if alpha.name not in count:
#             count[alpha.name] = 0
#         count[alpha.name] += 1


# # PreFOMCAnnouncementDrift
# alpha = Alphas.PreFOMCAnnouncementDrift
# for f in fed:
#     holdingPeriod = bDays.slice_indexer(f - rd(days=1), f)

#     if len(bDays[holdingPeriod]) > 1:

#         start, end = getHoldingPeriodRange(
#             bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#         )

#         schedule.loc[start.date(), (alpha, "from")] = start
#         schedule.loc[start.date(), (alpha, "to")] = end

#         if alpha.name not in count:
#             count[alpha.name] = 0
#         count[alpha.name] += 1


# # WindowDressing
# monthsToTrade = [n for n in range(1, 13, 1) if n not in [7, 8, 9]]
# alpha = Alphas.WindowDressing
# for m in monthsToTrade:
#     d = dt.datetime(dt.datetime.now().year, m, 26)
#     holdingPeriod = bDays.slice_indexer(d, d + rd(days=10))

#     if len(bDays[holdingPeriod]) > 1:

#         start, end = getHoldingPeriodRange(
#             bDays[holdingPeriod][0], bDays[holdingPeriod][-1], alpha
#         )

#         schedule.loc[start.date(), (alpha, "from")] = start
#         schedule.loc[start.date(), (alpha, "to")] = end

#         if alpha.name not in count:
#             count[alpha.name] = 0
#         count[alpha.name] += 1


# # ShortSuperstar


# # TaxGameLONG
# monthsToTrade = [12]
# alpha = Alphas.TaxGameLONG
# for m in monthsToTrade:
#     start = dt.datetime(dt.datetime.now().year, m, 23)
#     end = dt.datetime(dt.datetime.now().year, m, 30)
#     o = bDays.slice_indexer(start, start + rd(days=10))
#     c = bDays.slice_indexer(end, end + rd(days=5))

#     start, end = getHoldingPeriodRange(bDays[o][0], bDays[c][0], alpha)

#     schedule.loc[start.date(), (alpha, "from")] = start
#     schedule.loc[start.date(), (alpha, "to")] = end

#     if alpha.name not in count:
#         count[alpha.name] = 0
#     count[alpha.name] += 1


# # TaxGameSHORT
# monthsToTrade = [1]
# alpha = Alphas.TaxGameSHORT
# for m in monthsToTrade:
#     start = dt.datetime(dt.datetime.now().year + 1, m, 2)
#     end = dt.datetime(dt.datetime.now().year + 1, m, 17)
#     o = bDays.slice_indexer(start, start + rd(days=10))
#     c = bDays.slice_indexer(end, end + rd(days=5))

#     start, end = getHoldingPeriodRange(bDays[o][0], bDays[c][0], alpha)

#     schedule.loc[start.date(), (alpha, "from")] = start
#     schedule.loc[start.date(), (alpha, "to")] = end

#     if alpha.name not in count:
#         count[alpha.name] = 0
#     count[alpha.name] += 1


# # XMasRally
# monthsToTrade = [12]
# alpha = Alphas.XMasRally
# for m in monthsToTrade:
#     start = dt.datetime(dt.datetime.now().year, m, 15)
#     end = start + rd(days=21)
#     o = bDays.slice_indexer(start, start + rd(days=10))
#     c = bDays.slice_indexer(end, end + rd(days=5))

#     start, end = getHoldingPeriodRange(bDays[o][0], bDays[c][0], alpha)

#     schedule.loc[start.date(), (alpha, "from")] = start
#     schedule.loc[start.date(), (alpha, "to")] = end

#     if alpha.name not in count:
#         count[alpha.name] = 0
#     count[alpha.name] += 1

if __name__ == "__main__":

    # print(schedule)
    # print(count)

    algo = QCAlgorithm()
    cal = TradingCalendar(algo)
    # print(cal.Schedule[Alphas.TurnaroundTuesday])
    # asd = TurnaroundTuesday(algo)
    # dtNow = dt.datetime.now()
    # print(dtNow)
    # print(asd.getHoldingPeriodRange(dtNow, dtNow + rd(days=2)))

    cal.scheduleAlphas()

    for alpha in Config.strats:
        print(alpha)
        print(cal.Schedule[alpha].dropna())
        print(cal.Schedule[alpha].dropna().values)

    # TODO Implement saving calender feature
    # TODO move from QC Backtesting to dev branch
