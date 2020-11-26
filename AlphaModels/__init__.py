try:
    from .FridayGoldRush import FridayGoldRush
    from .TurnaroundTuesday import TurnaroundTuesday
    from .InterestsOverWeekEnd import InterestsOverWeekEnd
    from .ShortSummer import ShortSummer
    from .EuroBoost import EuroBoost
    from .EuroBust import EuroBust
    from .PreFOMCAnnouncementDrift import PreFOMCAnnouncementDrift
    from .BuyTripleWitching import BuyTripleWitching
    from .WindowDressing import WindowDressing
    from .SellTripleWitching import SellTripleWitching
except:
    pass
#     from FridayGoldRush import FridayGoldRush
#     from TurnaroundTuesday import TurnaroundTuesday
#     from InterestsOverWeekEnd import InterestsOverWeekEnd
#     from ShortSummer import ShortSummer
#     from EuroBoost import EuroBoost
#     from EuroBust import EuroBust
#     from PreFOMCAnnouncementDrift import PreFOMCAnnouncementDrift
#     from BuyTripleWitching import BuyTripleWitching
#     from WindowDressing import WindowDressing
#     from SellTripleWitching import SellTripleWitching

# from os.path import dirname, basename, isfile, join
# import glob
# modules = glob.glob(join(dirname(__file__), "*.py"))
# __all__ = [ basename(f)[:-3] for f in modules if isfile(f) and not f.endswith('__init__.py')]