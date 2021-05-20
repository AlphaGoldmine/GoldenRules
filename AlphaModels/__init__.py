try:
    from AlphaModels.FridayGoldRush import FridayGoldRush
    from AlphaModels.TurnaroundTuesday import TurnaroundTuesday
    from AlphaModels.InterestsOverWeekEnd import InterestsOverWeekEnd
    from AlphaModels.ShortSummer import ShortSummer
    from AlphaModels.EuroBoost import EuroBoost
    from AlphaModels.EuroBust import EuroBust
    from AlphaModels.PreFOMCAnnouncementDrift import PreFOMCAnnouncementDrift
    from AlphaModels.BuyTripleWitching import BuyTripleWitching
    from AlphaModels.WindowDressing import WindowDressing
    from AlphaModels.SellTripleWitching import SellTripleWitching
    from AlphaModels.TaxGameLONG import TaxGameLONG
    from AlphaModels.TaxGameSHORT import TaxGameSHORT
    from AlphaModels.XMasRally import XMasRally
except:
    from clr import AddReference
    AddReference("QuantConnect.Algorithm")
    AddReference("QuantConnect.Algorithm.Python")
    AddReference("QuantConnect.Algorithm.Python.AlphaModels")
    from QuantConnect import *
    from QuantConnect.Algorithm import *
    from QuantConnect.Algorithm.Python import *
    from QuantConnect.Algorithm.Python.AlphaModels import *