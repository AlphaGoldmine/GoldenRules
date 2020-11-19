from apiSecrets import apiKey
import pytz
import re

class TradingActivityLogger:
    insightsUrl = "https://api.alpha.stein.ovh/algo/insights"
    fillEventsUrl = "https://api.alpha.stein.ovh/algo/fillevents"
    ny = pytz.timezone("America/New_York")
    
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def pushOrderFillEvent(self, order, orderEvent):
        spiltHash = re.compile(r"#(\w+)")
        splitOther = re.compile(r"- ([a-zA-Z0-9][^-]+)")
        tags = spiltHash.findall(order.Tag)
        if len(tags) < 2:
            tags = [order.Tag, "ALPHA"]
            
        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "action": tags[0],
            "datetime": str(order.LastFillTime.astimezone(self.ny)),
            "price": str(orderEvent.FillPrice),
            "quantity": str(order.Quantity),
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "orderType": order.__class__.__name__,
            "orderFee": str(orderEvent.OrderFee.Value.Amount),
            "tag": str(splitOther.findall(order.Tag)),
            "orderId": str(order.Id),
            "brokerId": str(order.BrokerId),
        }
        self.algorithm.Download(self.fillEventsUrl, headers)
    
    def pushInsights(self, insight, direction):
        headers = {
            'apikey': apiKey,
            "symbol": str(insight.Symbol),
            "alpha": insight.SourceModel,
            "datetime": str(insight.GeneratedTimeUtc),
            "direction": str(direction),
            "confidence": str(insight.Confidence) if insight.Confidence is not None else str(1.0),
        }
        self.algorithm.Download(self.insightsUrl, headers)