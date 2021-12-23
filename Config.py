import pytz, re, json
from pathlib import Path


def pathTo(alpha):
    return Path(f"{ALPHA_IN_USE}/{alpha}/True")


def initializeAlphasInUse(alphaPath):
    for alpha in STRATS:
        Path.mkdir(alphaPath / alpha, exist_ok=True, parents=True)


def isTraded(alpha):
    return Path.is_file(pathTo(alpha))


def clearTrade(alpha):
    """Deletes a file if an open position existed

    Args:
        alpha (str): Alpha

    Returns:
        bool: Returns False, needed for boolean flag in Alphas
    """
    if isTraded(alpha):
        Path.unlink(pathTo(alpha))


def addTrade(alpha):
    """Creates a file if a position was opened.

    Args:
        alpha (str): Alpha

    Returns:
        bool: Returns True, needed for boolean flag in Alphas
    """
    if not isTraded(alpha):
        Path.touch(pathTo(alpha))


def splitTag(tag):
    tags = re.compile(r"#(\w+)").findall(tag)
    if len(tags) < 2:
        tags = [tag, "@UserName"]
    return tags


def reverseDict(dct):
    symbolAlphaMap = {}
    for k, v in dct.items():
        if v in symbolAlphaMap:
            symbolAlphaMap[v].append(k)
        else:
            symbolAlphaMap[v] = [k]
    return symbolAlphaMap


def loadConfJson(confJsonPath):
    return json.loads(
        re.sub(
            "\s//.*",
            "",
            "".join(line for line in open(confJsonPath, "r")),
            flags=re.MULTILINE,
        )
    )


WORK_DIR = Path("/Lean")
if WORK_DIR.exists():
    ALPHA_IN_USE = Path("/Lean/Algorithm.Python/AlphasInUse")
    confJsonPath = "/Lean/Launcher/bin/Debug/config.json"
else:
    ALPHA_IN_USE = Path("/home/xetra/AlphaGoldmine/Lean/Algorithm.Python/AlphasInUse")
    confJsonPath = "/home/xetra/AlphaGoldmine/Lean/Launcher/bin/Debug/config.json"

# ====================================
# read config.json
confJson = loadConfJson(confJsonPath)
apiKey = confJson["AG_APIKEY"]
oandaToken = "Bearer " + confJson["oanda-access-token"]
apiURL = confJson["AG_APIURL"]
oandaUrl = confJson["oandaUrl"]
accId = confJson["oanda-account-id"]

# ====================================
# ALPHAS
STRATS = confJson["strats"]

# ====================================
# Postions Risk Per Trade
if "positionRisk" not in confJson:
    POSITION_RISK = 0.02
else:
    POSITION_RISK = confJson["positionRisk"]

# ====================================
# push or pull to/from DB
cbstatementsUrl = f"https://{apiURL}/market/alternative/cbstatements"
insightsUrl = f"https://{apiURL}/algo/insights"
fillEventsUrl = f"https://{apiURL}/algo/fillcancelevents"
updateTradeUrl = f"https://{apiURL}/algo/updateTrade"
getTradebookUrl = f"https://{apiURL}/algo/getTradebook"

# ====================================
EU_TZ = pytz.timezone("Europe/Berlin")
NY_TZ = pytz.timezone("America/New_York")

# ====================================
# ALPHA_IN_USE = "/Lean/Algorithm.Python/AlphasInUse"
CALENDAR_PATH = ALPHA_IN_USE / "TradingCalendar.h5"
TRADEBOOK_PATH = ALPHA_IN_USE / "tradeBook.json"

# ====================================
# RISK CONTROL
STOP_LOSSES = {
    "TurnaroundTuesday": 50,
    "FridayGoldRush": 50,
    "InterestsOverWeekEnd": 20,
    "ShortSummer": 600,
    "EuroBoost": 0.0100,
    "EuroBust": 0.0250,
    "PreFOMCAnnouncementDrift": 40,
    "BuyTripleWitching": 100,
    "WindowDressing": 100,
    "SellTripleWitching": 350,
    "ShortSuperstar": 70,
    "TaxGameLONG": 0.006,
    "TaxGameSHORT": 0.012,
    "XMasRally": 100,
}


initializeAlphasInUse(ALPHA_IN_USE)

