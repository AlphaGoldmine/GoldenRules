import datetime
class FridayGoldRushAlphaModel(AlphaModel):
    def __init__(self):
        self.Name = self.__class__.__name__
        self.symbol = None
        self.predictionInterval = timedelta(days=1)
        self.marketIsTradable = False
    
    def OnSecuritiesChanged(self, algorithm, changes):
        for added in changes.AddedSecurities:
            if str(added.Symbol) == "XAUUSD":
                self.symbol = added.Symbol
                break

    def Update(self, algorithm, data):
        dt = algorithm.Time
        insights = []
        
        # check if Thursday and Friday are business days otherwise do nothing
        if dt.weekday() == 3:
            calendar = algorithm.TradingCalendar.GetDaysByType(
                TradingDayType.BusinessDay, dt.date(), dt.date() + timedelta(days=1)
                )
            tradingDays = [i.Date for i in calendar]
            
            if len(tradingDays) >= 2:
                self.marketIsTradable = True
        
        if not self.marketIsTradable: return insights

        if dt.weekday() == 3 and dt.time() == datetime.time(15,40):
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Up)
            )
        elif dt.weekday() == 4 and dt.time() == datetime.time(15,40):
            insights.append(
                Insight.Price(self.symbol, self.predictionInterval, InsightDirection.Flat)
            )
            self.marketIsTradable = False

        return insights