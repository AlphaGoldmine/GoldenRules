from QCImports import *
from datetime import timedelta

import pytz
import pandas as pd

class PreFOMCAnnouncementDrift(AlphaModel):
    def __init__(self, symbol, fedStatemtents, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.fedStatemtents = fedStatemtents
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.openAt = (12,0)
        self.closeAt = (14,10)
        
        self.entryDates = [date-timedelta(days=1) for date in self.fedStatemtents]

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        # DEBUG ---------
        

        # Europe/Berlin America/New_York
        ny = pytz.timezone("America/New_York")

        dtAware = ny.localize(dt)
        
        if dt.date() in self.entryDates and (dtAware.hour, dtAware.minute) == self.openAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.date() in self.fedStatemtents and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )

        return insights