import pytz, re, json

ALPHAS = [
    # "TurnaroundTuesday",
    # "FridayGoldRush",
    # # "InterestsOverWeekEnd",
    # "ShortSummer",
    # # "EuroBoost",
    # "EuroBust",
    # "PreFOMCAnnouncementDrift",
    # "BuyTripleWitching",
    # # "WindowDressing",
    # "SellTripleWitching",
    # # "ShortSuperstar",
    "TaxGameLONG",
    "TaxGameSHORT",
    # "XMasRally",
]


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


confJsonPath = "/Lean/Launcher/bin/Debug/config.json"
CONFIG_FILE = loadConfJson(confJsonPath)

# ====================================
EU_TZ = pytz.timezone("Europe/Berlin")
NY_TZ = pytz.timezone("America/New_York")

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

POSITION_RISK = 0.05

VOLATILITY_MULTIPLIER = 1.5

MONTHLY_WEIGHTS = {
    0: 3.45,
    1: 1.67,
    2: 2.36,
    3: 1.58,
    4: 2.14,
    5: 3.53,
    6: 1.71,
    7: 2.12,
    8: 2.1,
    9: 1.0,
    10: 2.35,
    11: 5.0,
}


################################################################
# IMPORTANT NOTE. Therse Values were used to calculate perforamnceByMonth

# performanceMatrix = {
#     2000:[0,0,0,0,0,0,0,0,0,0,0,0],
#     2001:[0,0,0,0,0,0,0,0,0,0,0,0],
#     2002:[0,0,0,0,0.8,-1.7,1.7,1.3,-0.3,-0.1,-0.6,6.4],
#     2003:[-3.6,-0.9,-0.5,2.1,-0.6,2,-0.2,5.2,1.8,2.3,2,3.6],
#     2004:[-3.3,-0.7,3.5,0,4.6,-0.1,-1.1,-1.5,-0.4,-0.1,-0.7,11.3],
#     2005:[12.1,3.4,0.7,0.8,3.7,4.4,1.3,2.3,3.8,-0.6,4.5,-4.1],
#     2006:[-4.3,4.2,-0.3,3.6,-1.6,-0.8,0.2,-0.4,1.6,-1.7,1.9,3.9],
#     2007:[15.5,0.3,-1.5,1.4,1.6,3.8,-0.1,10.5,-5.3,1.9,-0.3,26.4],
#     2008:[-8.5,1.9,8.6,4.1,6.7,4.7,6.8,10.2,1.6,-3,3.2,8.1],
#     2009:[44.8,1.4,9.8,1.2,-2.7,0.6,-0.1,-1.9,4.9,-0.6,4.2,3.2],
#     2010:[-5.2,4,5.3,-0.5,10,7.2,-4,5.7,-6.8,1.5,5,18.5],
#     2011:[1.1,2,-1,4.6,11.4,0.4,0.6,-4,11.4,2.6,1.1,1.1],
#     2012:[10.5,-4.8,1.6,1.3,0.3,14,1.8,0.8,4.2,-2.1,-1.5,-3.5],
#     2013:[-0.6,2,2,-6.8,-2.1,11.9,0.2,-2.4,1.5,-1.9,0.7,9.6],
#     2014:[6.4,1,0.1,3.5,0.4,-0.7,-0.7,-1.4,2.6,-0.9,5.3,-0.9],
#     2015:[12.5,0.3,-4.5,-1.6,0.2,5.4,8,10.7,7.7,1.4,2.6,11.8],
#     2016:[2.5,7.5,0.9,-1,2.1,19.3,-1.8,-2,-4,1.2,-6.3,3],
#     2017:[-1.9,2,1.2,1.1,0.8,2.7,3.1,1.5,-0.4,0.8,0.3,9.2],
#     2018:[2.4,-4.3,-0.4,-0.8,1,6.8,0.8,3.9,-4,2.9,1.7,-2.1],
#     2019:[3.9,2.6,3,0.3,4.2,-0.1,-1.9,-0.2,6.6,-4.7,0.9,8.8],
#     2020:[7.6,-2,10.7,3.6,2,13.7,4.4,-2.6,10.6,-3.2,15.5,11.2],
#     2021:[-8.8,-0.5,5,-1,-6,-9.3,3.3,0.9,-2.6,-0.5,3.6,19.5],
#     2022:[19.6,10.8,16.1,-5.9,-0.3,-6.8,-3.5,]
# }
