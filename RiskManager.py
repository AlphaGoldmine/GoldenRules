from AlgorithmImports import *
from tradeBook import TradeBook, Trade
import Config
import api
import datetime as dt

class RiskManager:
    def __init__(self, algo: QCAlgorithm, tradeBook: TradeBook):
        self.algo = algo
        self.tradeBook = tradeBook
        self.alphaSymbolMapReversed = Config.reverseDict(self.algo.alphaSymbolMap)

    def onData(self, data: Slice):
        if not self.tradeBook.book.keys():
            return
        
        for symbol in data.Keys():
            alpha = self.alphaSymbolMapReversed[symbol]
            
            if alpha not in self.tradeBook.book.keys():
                continue
            
            trade:Trade = self.tradebook.getTrade(alpha)
            
            if trade.direction == InsightDirection.Up:
                if data[trade.symbol].Close >= trade.stopLoss:
                    self.emitExitInsight(trade)
            
            elif trade.direction == InsightDirection.Down:
                if data[trade.symbol].Close < trade.stopLoss:
                    self.emitExitInsight(trade)
    
    def emitExitInsight(self,trade):
        if api.tradeExists(trade.alpha):
            self.algo.EmitInsights(
                [
                    Insight.Price(
                        trade.symbol,
                        dt.timedelta(days=1),
                        InsightDirection.Flat,
                        sourceModel=trade.alpha,
                        confidence=1,
                    )
                ]
            )