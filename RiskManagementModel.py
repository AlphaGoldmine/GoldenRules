from AlgorithmImports import *
from tradeBook import getOpenTrades
import Config
import api
import datetime as dt


class StopLossRiskManagementModel(RiskManagementModel):
    def __init__(self, algo: QCAlgorithm):
        self.algo = algo
        self.alphaSymbolMapReversed = Config.reverseDict(self.algo.alphaSymbolMap)

    def ManageRisk(self, algorithm: QCAlgorithm, targets):
        tradeBook = getOpenTrades(self.algo)

        if not tradeBook.keys():
            return []

        for s in algorithm.Securities.Keys:
            security = algorithm.Securities[s]
            alphas = self.alphaSymbolMapReversed[security.Symbol]

            for alpha in alphas:

                if alpha not in tradeBook.keys():
                    continue

                trade: Trade = tradeBook[alpha]

                if trade.direction == InsightDirection.Up:
                    if security.Close >= trade.stopLoss:
                        self.emitExitInsight(trade)

                elif trade.direction == InsightDirection.Down:
                    if security.Close <= trade.stopLoss:
                        self.emitExitInsight(trade)
        return []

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
