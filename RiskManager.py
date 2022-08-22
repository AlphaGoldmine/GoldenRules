from AlgorithmImports import *
from tradeBook import Trade, getOpenTrades
import Config
import api
import datetime as dt


class RiskManager:
    def __init__(self, algo: QCAlgorithm):
        self.algo = algo
        self.alphaSymbolMapReversed = Config.reverseDict(self.algo.alphaSymbolMap)

    def onData(self, data: Slice):
        tradeBook = getOpenTrades(self.algo)

        if not tradeBook.keys():
            return

        for symbol in data.Keys:
            alphas = self.alphaSymbolMapReversed[symbol]

            for alpha in alphas:

                if alpha not in tradeBook.keys():
                    continue

                trade: Trade = tradeBook[alpha]

                if trade.direction == InsightDirection.Up:
                    if data[trade.symbol].Close >= trade.stopLoss:
                        self.emitExitInsight(trade)

                elif trade.direction == InsightDirection.Down:
                    if data[trade.symbol].Close <= trade.stopLoss:
                        self.emitExitInsight(trade)

    def emitExitInsight(self, trade):
        if not api.tradeExists(trade.alpha):
            return
        self.algo.EmitInsights(
            [
                Insight.Price(
                    trade.symbol,
                    dt.timedelta(days=1),
                    InsightDirection.Flat,
                    sourceModel=f"#STOP#{trade.alpha}",
                    confidence=1,
                )
            ]
        )
