import requests, pytz, re, json, os


class Config:
    # ====================================
    # read config.json
    confJsonPath = "/Lean/Launcher/bin/Debug/config.json"
    # confJson = json.loads(
    #     re.sub(
    #         "\s//.*",
    #         "",
    #         "".join(line for line in open(confJsonPath, "r")),
    #         flags=re.MULTILINE,
    #     )
    # )
    # apiKey = confJson["AG_APIKEY"]
    # oandaToken = "Bearer " + confJson["oanda-access-token"]
    # apiURL = confJson["AG_APIURL"]
    # oandaUrl = confJson["oandaUrl"]
    # accId = confJson["oanda-account-id"]

    # ====================================
    # STRATS
    # strats = confJson["strats"]

    # ====================================
    # Postions Risk Per Trade
    # if "positionRisk" not in confJson:
    #     positionRisk = 0.05
    # else:
    #     positionRisk = confJson["positionRisk"]

    # ====================================
    # push or pull to/from DB
    # cbstatementsUrl = f"https://{apiURL}/market/alternative/cbstatements"
    # insightsUrl = f"https://{apiURL}/algo/insights"
    # fillEventsUrl = f"https://{apiURL}/algo/fillcancelevents"
    # updateTradeUrl = f"https://{apiURL}/algo/updateTrade"
    # getTradebookUrl = f"https://{apiURL}/algo/getTradebook"

    # ====================================
    ny = pytz.timezone("America/New_York")

    # ====================================
    orderStatus = {
        5: "Canceled",
        8: "CancelPending",
        3: "Filled",
        7: "Invalid",
        0: "New",
        6: "None",
        2: "PartiallyFilled",
        1: "Submitted",
        9: "UpdateSubmitted",
    }

    # ====================================
    spiltHash = re.compile(r"#(\w+)")
    splitOther = re.compile(r"- ([a-zA-Z0-9][^-]+)")
    emergencySplit = re.compile(r"(\w+) - ")

    # ====================================
    # AlphasInUse = "/Lean/Algorithm.Python/AlphasInUse"


def pathTo(alpha):
    return os.path.join(Config.AlphasInUse, alpha, "True")


def isTraded(alpha):
    return os.path.isfile(pathTo(alpha))


def clearTrade(alpha):
    """Deletes a file if an open position existed

    Args:
        alpha (str): Alpha

    Returns:
        bool: Returns False, needed for boolean flag in Alphas
    """
    if isTraded(alpha):
        os.remove(pathTo(alpha))
    return False


def addTrade(alpha):
    """Creates a file if a position was opened.

    Args:
        alpha (str): Alpha

    Returns:
        bool: Returns True, needed for boolean flag in Alphas
    """
    if not isTraded(alpha):
        os.mknod(pathTo(alpha))
    return True


class Req:
    @staticmethod
    def post(target, body):
        requests.post(target, headers={"apikey": Config.apiKey}, json=body)


class Utility:
    @staticmethod
    def asArray(l):
        l2str = ",".join(f'"{x}"' for x in l)
        return f"{{{l2str}}}"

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

        body = {
            "symbol": str(order.Symbol),
            "alpha": tags[1],
            "action": action,
            "datetime": str(
                order.LastFillTime.astimezone(Config.ny).replace(tzinfo=None)
                if order.LastFillTime is not None
                else algorithm.Time
            ),
            "fillPrice": orderEvent.FillPrice,
            "stopLimitPrice": [
                orderEvent.StopPrice if orderEvent.StopPrice is not None else 0,
                orderEvent.LimitPrice if orderEvent.LimitPrice is not None else 0,
            ],
            "currency": order.PriceCurrency,
            "quantity": order.Quantity,
            "securityType": algorithm.Securities[order.Symbol].__class__.__name__,
            "orderType": order.__class__.__name__,
            "orderStatus": Config.orderStatus[orderEvent.Status],
            "orderFee": orderEvent.OrderFee.Value.Amount,
            "tag": Config.splitOther.findall(order.Tag),
            "orderId": order.Id,
            "brokerId": order.BrokerId,
        }
        Req.post(Config.fillEventsUrl, body)

    @staticmethod
    def pushInsights(insight, direction):
        body = {
            "symbol": str(insight.Symbol),
            "alpha": insight.SourceModel,
            "datetime": str(
                insight.GeneratedTimeUtc.astimezone(Config.ny).replace(tzinfo=None)
            ),
            "direction": direction,
            "confidence": insight.Confidence if insight.Confidence is not None else 1.0,
        }
        Req.post(Config.insightsUrl, body)

    @staticmethod
    def pushUpdateTrade(_book):
        book = _book.copy()
        Req.post(Config.updateTradeUrl, book)
