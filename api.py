import requests

USER = "dummy"
API_URL = "http://host.docker.internal:80/goldenRules"


class TradeRequest:
    alpha: str
    quantity: float
    stopLoss: float
    active: bool


def tradeExists(alpha):
    body = {"user": USER, "alpha": alpha}
    return requests.get(f"{API_URL}/tradeExists", json=body)


def getAllOpenTrades():
    return requests.get(f"{API_URL}/getAllOpenTrades/{USER}")


def openTrade(trade):
    body = {
        "user": USER,
        "alpha": trade.alpha,
        "stopLoss": trade.stopLoss,
        "quantity": trade.quantity,
    }
    return requests.post(f"{API_URL}/openTrade", json=body)


def closeTrade(alpha):
    body = {"user": USER, "alpha": alpha}
    res = requests.post(f"{API_URL}/closeTrade", json=body)
    return res


def pushTradingCalendar(calendar):
    body = []
    for alpha in calendar.keys():
        for entries in calendar[alpha]:
            entry = {
                "user": USER,
                "alpha": alpha,
                "start": entries["start"],
                "end": entries["end"],
            }
            body.append(entry)
    return requests.post(f"{API_URL}/tradingCalendar/push", json=body)
