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
    # import os
    # import sys

    # # Find the directory containing quantconnect-stubs (usually site-packages)
    # current_path = os.path.dirname(__file__)
    # while os.path.basename(current_path) != "QuantConnect":
    #     current_path = os.path.dirname(current_path)
    # current_path = os.path.dirname(current_path)

    # # Temporarily remove the directory containing quantconnect-stubs from sys.path
    # original_path = sys.path[:]
    # sys.path.remove(current_path)

    # # Import the C# version of the current namespace
    # del sys.modules["QuantConnect.Algorithm.Python.AlphaModels"]
    # from clr import AddReference
    # AddReference("QuantConnect.Algorithm.Python.AlphaModels")
    # from QuantConnect.Algorithm.Python.AlphaModels import *

    # # Restore sys.path
    # sys.path = original_path
    pass

