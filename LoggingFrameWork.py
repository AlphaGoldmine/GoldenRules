from apiSecrets import apiKey

class TradingActivityLogger:
    openPositionsUrl = "https://api.alpha.stein.ovh/algo/openPositions"
    closedPositionsUrl = "https://api.alpha.stein.ovh/algo/closedPositions"
    insightsUrl = "https://api.alpha.stein.ovh/algo/insights"
    
    @staticmethod
    def pushOpenPosition(algorithm, order, orderEvent, alpha):
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": alpha,
            "entryTime": str(order.LastFillTime),
            "entryPrice": str(orderEvent.FillPrice),
            # "stopPrice": str(stopPrice),
            "quantity": str(order.Quantity),
            "securityType": str(order.SecurityType)
        }
        algorithm.Download(TradingActivityLogger.openPositionsUrl, headers)
    
    @staticmethod
    def pushClosedPosition(algorithm, order, orderEvent, alpha):
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": alpha,
            "exitTime": str(order.LastFillTime),
            "exitPrice": str(orderEvent.FillPrice),
            "quantity": str(order.Quantity),
        }
        algorithm.Download(TradingActivityLogger.closedPositionsUrl, headers)
    
    @staticmethod
    def pushInsights(algorithm, insight, direction):
        headers = {
            'apikey': apiKey,
            "symbol": str(insight.Symbol),
            "alpha": insight.SourceModel,
            "timeUtc": str(insight.GeneratedTimeUtc),
            "direction": str(direction),
            "confidence": str(insight.Confidence)
        }
        algorithm.Download(TradingActivityLogger.insightsUrl, headers)