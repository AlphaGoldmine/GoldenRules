from apiSecrets import apiKey
import pytz
import re

class TradingActivityLogger:
    insightsUrl = "https://api.alpha.stein.ovh/algo/insights"
    fillEventsUrl = "https://api.alpha.stein.ovh/algo/fillcancelevents"
    ny = pytz.timezone("America/New_York")
    orderStatus = {
        5: 'Canceled',
        8: 'CancelPending', 
        3: 'Filled', 
        7: 'Invalid', 
        0: 'New', 
        6: 'None', 
        2: 'PartiallyFilled', 
        1: 'Submitted', 
        9: 'UpdateSubmitted'
    }
    
    def __init__(self, algorithm):
        self.algorithm = algorithm

    def pushFillCancelEvent(self, order, orderEvent):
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
            "datetime": str(order.LastFillTime.astimezone(self.ny).replace(tzinfo=None)),
            "fillPrice": str(orderEvent.FillPrice),
            "stopLimitPrice": str([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "currency": order.PriceCurrency,
            "quantity": str(order.Quantity),
            "securityType": self.algorithm.Securities[order.Symbol].__class__.__name__,
            "orderType": order.__class__.__name__,
            "orderStatus": self.orderStatus[orderEvent.Status],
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
            "datetime": str(insight.GeneratedTimeUtc.astimezone(self.ny).replace(tzinfo=None)),
            "direction": str(direction),
            "confidence": str(insight.Confidence) if insight.Confidence is not None else str(1.0),
        }
        self.algorithm.Download(self.insightsUrl, headers)