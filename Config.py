import pytz, re, json

# ====================================
# read config.json
confJsonPath = "/Lean/Launcher/bin/Debug/config.json"
confJson = json.loads(
    re.sub(
        "\s//.*",
        "",
        "".join(line for line in open(confJsonPath, "r")),
        flags=re.MULTILINE,
    )
)
apiKey = confJson["AG_APIKEY"]
oandaToken = "Bearer " + confJson["oanda-access-token"]
apiURL = confJson["AG_APIURL"]
oandaUrl = confJson["oandaUrl"]
accId = confJson["oanda-account-id"]

# ====================================
# STRATS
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

# ====================================
CALENDAR_PATH = "/Lean/Algorithm.Python/AlphasInUse/TradingCalendar.h5"

