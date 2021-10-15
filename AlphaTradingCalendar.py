from QCImports import *
from Config import ALPHA_IN_USE
from Alphas import *

from dateutil.relativedelta import relativedelta as rd
import pandas as pd
import os

from typing import Dict


class TradingCalendar:
    def __init__(
        self,
        algo: QCAlgorithm,
        path=os.path.join(ALPHA_IN_USE, "TradingCalendar.h5"),
        t0=None,
        t_1=1,
        t1=1,
    ) -> None:

        self.Algo = algo
        self.path = path
        self.alphas = self.Algo.alphas

        self.t0 = self.Algo.Time if t0 is None else t0
        self.t1 = self.t0 + rd(months=t1)
        self.t_1 = self.t0 - rd(months=t_1)
        self.Schedule: pd.DataFrame = self.__initializeSchedule()
        self.count = {}

        self.AlphaInstances: Dict[str, AlphaSettings] = {}

    def __initializeSchedule(self):
        calendar = self.Algo.TradingCalendar.GetDaysByType(
            TradingDayType.BusinessDay, self.t_1, self.t1
        )
        rIdx = pd.Index([i.Date.date() for i in calendar])
        cIdx = pd.MultiIndex.from_product([self.alphas, ["from", "to", "direction"]])
        schedule = pd.DataFrame(index=rIdx, columns=cIdx)
        self.Algo.Debug(
            f"Schedule initialized from {self.t_1.date()} to {self.t1.date()}"
        )
        return schedule

    def scheduleAlphas(self):
        alphasAdded = []
        for alpha in self.alphas:
            instance: AlphaSettings = globals()[alpha](self.Algo)
            instance.scheduleAlpha(self.Schedule)

            self.AlphaInstances[alpha] = instance

            if self.Schedule[alpha].dropna().shape[0] > 0:
                alphasAdded.append(alpha)

        self.Algo.Debug(f"{len(alphasAdded)} from {len(self.alphas)} Alphas scheduled")

        self.Algo.Debug(
            f"Missing Alphas: {list(sorted(set(self.alphas)-set(alphasAdded)))}"
        )

        result = {}
        for alpha in self.alphas:
            result[alpha] = self.Schedule[alpha].dropna().shape[0]
        self.Algo.Debug(result)

    def saveSchedule(self):
        self.Schedule.to_hdf(self.path, "cal")

    def loadSchedule(self):
        return pd.read_hdf(self.path, "cal")

    def getScheduledAlpha(self, alpha):
        return self.Schedule[alpha].dropna()
