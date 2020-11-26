from clr import AddReference
AddReference("System")
AddReference("QuantConnect.Common")
AddReference("QuantConnect.Algorithm")
AddReference("QuantConnect.Indicators")
AddReference("QuantConnect.Algorithm.Framework")

from System import *
from QuantConnect import *
from QuantConnect.Algorithm import *
from QuantConnect.Indicators import *
from QuantConnect.Algorithm.Framework import *
from QuantConnect.Algorithm.Framework.Alphas import *
QCAlgorithmFramework = QCAlgorithm
QCAlgorithmFrameworkBridge = QCAlgorithm
from datetime import timedelta

import pytz
import pandas as pd

class PreFOMCAnnouncementDrift(AlphaModel):
    def __init__(self, fedStatemtents):
        self.Name = self.__class__.__name__
        self.fedStatemtents = fedStatemtents
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.openAt = (12,0)
        self.closeAt = (14,10)
        
        self.entryDates = [date-timedelta(days=1) for date in self.fedStatemtents]

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "SPX500USD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        insights = []
        
        dt = algorithm.Time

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