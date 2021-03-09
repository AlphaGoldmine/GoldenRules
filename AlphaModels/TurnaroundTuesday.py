from QCImports import *
from datetime import timedelta
import pytz

class TurnaroundTuesday(AlphaModel):
    def __init__(self, symbol, debug):
        self.Name = self.__class__.__name__
        self.debug = debug
        self.symbol = symbol
        self.predictionInterval = timedelta(days=1)
        self.marketIsTradable = False

        self.openAt = (15,30)
        self.closeAt = (10,30)
        
        self.openedTrade = False

    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if added.Symbol == self.symbol:
                self.sma = Sma(algorithm, self.symbol)
                break


    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []

        # DEBUG -------
        if self.debug == "trade":
            insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
        # DEBUG ---------
        
        # check if Thursday and Friday are business days otherwise do nothing
        if dt.weekday() == 0:
            calendar = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=2)
                )
            tradingDays = [i.Date for i in calendar]
            
            if len(tradingDays) >= 2:
                self.marketIsTradable = True
        
        
        if not self.marketIsTradable: return insights
        if not self.sma.IsReady: return insights

        ny = pytz.timezone("America/New_York")
        dtAware = ny.localize(dt)
        
        if dt.weekday() == 0 and (dtAware.hour, dtAware.minute) == self.openAt:
            if self.sma.tradingBelow:
                insights.append(
                    Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
                )
                self.openedTrade = True
        
        if not self.openedTrade: return insights
        if dt.weekday() == 2 and (dtAware.hour, dtAware.minute) == self.closeAt:
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
            self.marketIsTradable = False
            self.openedTrade = False

        return insights


class Sma:
    '''Contains data specific to a symbol required by this model'''
    def __init__(self, algorithm, symbol):
        self.algorithm = algorithm
        self.symbol = symbol
        # self.sma = self.algorithm.SMA(self.symbol, 34, Resolution.Daily)
        self.sma = SimpleMovingAverage(34)
        self.algorithm.RegisterIndicator(self.symbol, self.sma, Resolution.Daily)
        self.warmUp()
    
    def warmUp(self):
        hist = self.algorithm.History(self.symbol, 34, Resolution.Daily)
        if not hist.empty:
            for i, row in hist.loc[self.symbol].iterrows():
                self.sma.Update(i, row["close"])
        
    @property
    def tradingBelow(self):
        return self.algorithm.Securities[self.symbol].Close < self.sma.Current.Value
    
    @property
    def IsReady(self):
        return self.sma.IsReady