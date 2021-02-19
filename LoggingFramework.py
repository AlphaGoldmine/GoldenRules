import requests
import pytz
import re
import os

apiKey = os.getenv("ALPHA_APIKEY")

class Config:
    cbstatementsUrl = "https://dev.api.alphagoldmine.com/api/market/alternative/cbstatements"
    insightsUrl = "https://dev.api.alphagoldmine.com/api/algo/insights"
    fillEventsUrl = "https://dev.api.alphagoldmine.com/api/algo/fillcancelevents"
    updateTradeUrl = "https://dev.api.alphagoldmine.com/api/algo/updateTrade"
    getTradebookUrl = "https://dev.api.alphagoldmine.com/api/algo/getTradebook"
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

    camelCase = {
        "symbol": "symbol",
        "alpha": "alpha",
        "currentUnits": "currentUnits",
        "state": "state",
        "oTime": "oTime",
        "oPrice": "oPrice",
        "initialUnits": "initialUnits",
        "securityType": "securityType",
        "currency": "currency",
        "oBrokerId": "oBrokerId",
        "fees": "fees",
        "unrealizedPL": "unrealizedPL",
        "marginUsed": "marginUsed",
        "financing": "financing",
        "realizedPL": "realizedPL",
        "cTime": "cTime",
        "cPrice": "cPrice",
        "cBrokerId": "cBrokerId",
    }

class Utility:
    @staticmethod
    def asArray(l):
        l2str = ','.join(f'"{x}"' for x in l)
        return f'{{{l2str}}}'
    
    @staticmethod
    def splitTag(tag):
        tags = Config.spiltHash.findall(tag)
        if len(tags) < 2:
            tags = [tag, "@UserName"]
        return tags

class TradingActivityLogger:
    
    @staticmethod
    def pushFillCancelEvent(algorithm, order, orderEvent):
        tags = Utility.splitTag(order.Tag)        
        spl = Config.emergencySplit.findall(tags[0])
        if not spl:
            action = tags[0]
        else:
            action = spl[0]

        body= {
            "symbol": order.Symbol,
            "alpha": tags[1],
            "action": action,
            "datetime": order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None) if order.LastFillTime is not None else algorithm.Time,
            "fillPrice": orderEvent.FillPrice,
            "stopLimitPrice": Utility.asArray([
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0, 
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0
                ]),
            "currency": order.PriceCurrency,
            "quantity": order.Quantity,
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderType": order.__class__.__name__,
            "orderStatus": Config.orderStatus[orderEvent.Status],
            "orderFee": orderEvent.OrderFee.Value.Amount,
            "tag": Utility.asArray(Config.splitOther.findall(order.Tag)),
            "orderId": order.Id,
            "brokerId": Utility.asArray(order.BrokerId),
        }
        requests.post(Config.fillEventsUrl, headers={'apikey': apiKey}, json={k:str(v) for k,v in body.items()})
    
    @staticmethod
    def pushInsights(insight, direction):
        body = {
            "symbol": insight.Symbol,
            "alpha": insight.SourceModel,
            "datetime": insight.GeneratedTimeUtc.astimezone(Config.ny).replace(tzinfo=None),
            "direction": direction,
            "confidence": insight.Confidence if insight.Confidence is not None else 1.0,
        }
        requests.post(Config.insightsUrl, headers={'apikey': apiKey}, json={k:str(v) for k,v in body.items()})
    
    @staticmethod
    def pushUpdateTrade(_book):
        book = _book.copy()
        colsToArray = ["cBrokerId", "oBrokerId"]
        for col in colsToArray:
            book[col] = Utility.asArray(book[col])
        requests.post(Config.updateTradeUrl, headers={'apikey': apiKey}, json={k:str(v) for k,v in book.items()})
