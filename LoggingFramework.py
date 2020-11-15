from apiSecrets import apiKey

class TradingActivityLogger:
    openPositionsUrl = "https://api.alpha.stein.ovh/algo/openPositions"
    closedPositionsUrl = "https://api.alpha.stein.ovh/algo/closedPositions"
    insightsUrl = "https://api.alpha.stein.ovh/algo/insights"
    fillEventsUrl = "https://api.alpha.stein.ovh/algo/fillEvents"
    
    @staticmethod
    def pushOrderFillEvent(algorithm, order, orderEvent, tags):
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "time": str(order.LastFillTime),
            "price": str(orderEvent.FillPrice),
            "quantity": str(order.Quantity),
            "securityType": str(order.SecurityType),
            "orderType": str(order.Type),
            "orderFee": str(orderEvent.OrderFee),
            "tag": tags[0],
            "orderId": str(order.Id),
            "brokerId": str(order.BrokerId),
        }
        algorithm.Download(TradingActivityLogger.fillEventsUrl, headers)
    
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
    
    @staticmethod
    def pushOpenPosition(algorithm, order, orderEvent, tags):
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "entryTime": str(order.LastFillTime),
            "entryPrice": str(orderEvent.FillPrice),
            "quantity": str(order.Quantity),
            "securityType": str(order.SecurityType),
            "orderType": str(order.Type),
            "tag": tags[0],
            "orderId": str(order.Id),
            "brokerId": str(order.BrokerId),
        }
        algorithm.Download(TradingActivityLogger.openPositionsUrl, headers)
    
    @staticmethod
    def pushClosedPosition(algorithm, order, orderEvent, tags):
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "exitTime": str(order.LastFillTime),
            "exitPrice": str(orderEvent.FillPrice),
            "quantity": str(order.Quantity),
            "securityType": str(order.SecurityType),
            "orderType": str(order.Type),
            "tag": tags[0],
            "orderId": str(order.Id),
            "brokerId": str(order.BrokerId),
        }
        algorithm.Download(TradingActivityLogger.closedPositionsUrl, headers)