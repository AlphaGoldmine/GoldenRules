from apiSecrets import apiKey
import pytz
import re

class Config:
    insightsUrl = "https://api.alpha.stein.ovh/algo/insights"
    fillEventsUrl = "https://api.alpha.stein.ovh/algo/fillcancelevents"
    tradeBookUrl = "https://api.alpha.stein.ovh/algo/tradeBook"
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
    spiltHash = re.compile(r"#(\w+)")
    splitOther = re.compile(r"- ([a-zA-Z0-9][^-]+)")
    emergencySplit = re.compile(r"(\w+) - ")

class Utility:
    @staticmethod
    def asArray(l):
        l2str = ','.join(f'"{x}"' for x in l)
        return f'{{{l2str}}}'


class TradingActivityLogger:
    
    @staticmethod
    def pushFillCancelEvent(algorithm, order, orderEvent):
        tags = Config.spiltHash.findall(order.Tag)
        if len(tags) < 2:
            tags = [order.Tag, "ALPHA"]
        
        spl = Config.emergencySplit.findall(tags[0])
        if not spl:
            action = tags[0]
        else:
            action = spl[0]

        headers = {
            'apikey': apiKey,
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "action": action,
            "datetime": str(order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)),
            "fillPrice": str(orderEvent.FillPrice),
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "currency": order.PriceCurrency,
            "quantity": str(order.Quantity),
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderType": order.__class__.__name__,
            "orderStatus": Config.orderStatus[orderEvent.Status],
            "orderFee": str(orderEvent.OrderFee.Value.Amount),
            "tag": Utility.asArray(Config.splitOther.findall(order.Tag)),
            "orderId": str(order.Id),
            "brokerId": Utility.asArray(order.BrokerId),
        }
        algorithm.Download(Config.fillEventsUrl, headers)
    
    @staticmethod
    def pushInsights(algorithm, insight, direction):
        headers = {
            'apikey': apiKey,
            "symbol": str(insight.Symbol),
            "alpha": insight.SourceModel,
            "datetime": str(insight.GeneratedTimeUtc.astimezone(Config.ny).replace(tzinfo=None)),
            "direction": str(direction),
            "confidence": str(insight.Confidence) if insight.Confidence is not None else str(1.0),
        }
        algorithm.Download(Config.insightsUrl, headers)
    
    @staticmethod
    def pushOpenTrade(algorithm, order, orderEvent, book):
        headers = {
            "apikey": apiKey,
            "symbol": str(order.Symbol),
            "alpha": book["alpha"],
            "state": "OPEN",
            "openTime": str(order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)),
            "openPrice": str(orderEvent.FillPrice),
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "iniQuantity": str(order.Quantity),
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderFee": str(orderEvent.OrderFee.Value.Amount),
            "currency": order.PriceCurrency,
            "oOrderId": str(order.Id),
            "oBrokerId": Utility.asArray(order.BrokerId),
            "unrealizedPL": str(book["unrealizedPL"]),
            "marginUsed": str(book["marginUsed"]),
        }
        algorithm.Download(Config.tradeBookUrl, headers)
    
    @staticmethod
    def pushUpdateTrade(algorithm, order, orderEvent, book):
        headers = {
            "apikey": apiKey,
            "symbol": str(order.Symbol),
            "alpha": book["alpha"],
            "state": "OPEN",
            "openTime": str(order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)),
            "openPrice": str(orderEvent.FillPrice),
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "iniQuantity": str(order.Quantity),
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderFee": str(orderEvent.OrderFee.Value.Amount),
            "currency": order.PriceCurrency,
            "oOrderId": str(order.Id),
            "oBrokerId": Utility.asArray(order.BrokerId),
        }
        algorithm.Download(Config.tradeBookUrl, headers)