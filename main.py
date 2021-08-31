from typing import List
from QCImports import *

try:
    from AlphaModels import *
except:
    from AlphaModelsImports import *

from BasicPortfolioConstructionModel import BasicPortfolioConstructionModel, Target
from LoggingFramework import Config, TradingActivityLogger, clearTrade
from TradeBook import TradeBook
import pandas as pd, numpy as np
import json, re
from datetime import timedelta
import os
from dateutil.parser import parse


class GoldenRules(QCAlgorithm):
    debug = os.getenv("DEBUG")

    def Initialize(self):
        # self.SetStartDate(2020, 1, 1)  # Set Start Date
        # self.SetEndDate(2020, 10, 8)  # Set End Date
        # self.SetCash(1000)  # Set Strategy Cash
        self.positionRisk = 0.05  # Set max portfolio loss percentage per trade

        self.SetTimeZone(TimeZones.NewYork)
        self.UniverseSettings.Resolution = Resolution.Minute
        self.Settings.FreePortfolioPercentage = 1
        # self.SetBrokerageModel(BrokerageName.OandaBrokerage, AccountType.Margin)

        if self.debug is not None:
            self.Debug(f"DEBUG MODE: {self.debug}")

        # Add Cfds
        self.DE30EUR = self.AddCfd("DE30EUR").Symbol
        self.DE10YBEUR = self.AddCfd("DE10YBEUR").Symbol
        self.SPX500USD = self.AddCfd("SPX500USD").Symbol
        self.US30USD = self.AddCfd("US30USD").Symbol
        self.XAUUSD = self.AddCfd("XAUUSD").Symbol

        # Add Forex
        self.EURUSD = self.AddForex("EURUSD").Symbol

        self.fedStatemtents = []
        self.getFedStatemtents()
        self.setAlphas(self.fedStatemtents, self.debug)
        self.stopLosses = self.getStrategyStopLosses()

        self.tradeBook = TradeBook(self)
        self.tradeBook.syncDB()
        # TODO #71 flags are reseting after algo restart leads to not issuing Insights

        self.SetPortfolioConstruction(
            BasicPortfolioConstructionModel(
                self.positionRisk, self.stopLosses, self.tradeBook
            )
        )

        self.SetExecution(SimpleExecutionModel())

        self.Schedule.On(
            self.DateRules.EveryDay(), self.TimeRules.At(1, 0), self.getFedStatemtents
        )
        self.Schedule.On(
            self.DateRules.EveryDay(), self.TimeRules.At(1, 0), self.tradeBook.syncDB
        )

        if self.debug in ["trade", "FridayGoldRush"]:
            self.Schedule.On(
                self.DateRules.EveryDay(),
                self.TimeRules.Every(timedelta(minutes=3)),
                self.liqDebug,
            )

    def liqDebug(self):
        self.Liquidate()
        for alpha in Config.AlphasInUse:
            clearTrade(alpha)

    def getFedStatemtents(self, url=Config.cbstatementsUrl):
        # data = pd.DataFrame(json.loads(self.Download(url,{'apiKey':Config.apiKey}))["rows"])
        # data["datetime"] = pd.to_datetime(data["datetime"]).dt.date
        # self.fedStatemtents = list(data["datetime"])

        #### fed Statements HARDFIX
        dates = ["16-Jun-21", "28-Jul-21", "22-Sep-21", "3-Nov-21", "15-Dec-21"]
        self.fedStatemtents = [parse(d).date() for d in dates]

    def OnOrderEvent(self, orderEvent):
        # push fill and cancel events
        if (
            orderEvent.Status == OrderStatus.Filled
            or orderEvent.Status == OrderStatus.Canceled
        ):
            order = self.Transactions.GetOrderById(orderEvent.OrderId)
            TradingActivityLogger.pushFillCancelEvent(self, order, orderEvent)

            if orderEvent.Status == OrderStatus.Filled:
                self.tradeBook.openTradeBook(order, orderEvent)

    def setAlphas(self, fedStatemtents, debug):
        self.initializeAlphasInUse()
        if "TurnaroundTuesday" in Config.strats:
            self.AddAlpha(TurnaroundTuesday(self.SPX500USD, debug))
        if "FridayGoldRush" in Config.strats:
            self.AddAlpha(FridayGoldRush(self.XAUUSD, debug))
        if "InterestsOverWeekEnd" in Config.strats:
            self.AddAlpha(InterestsOverWeekEnd(self.DE10YBEUR, debug))
        if "ShortSummer" in Config.strats:
            self.AddAlpha(ShortSummer(self.DE30EUR, debug))
        if "EuroBoost" in Config.strats:
            self.AddAlpha(EuroBoost(self.EURUSD, fedStatemtents, debug))
        if "EuroBust" in Config.strats:
            self.AddAlpha(EuroBust(self.EURUSD, fedStatemtents, debug))
        if "PreFOMCAnnouncementDrift" in Config.strats:
            self.AddAlpha(
                PreFOMCAnnouncementDrift(self.SPX500USD, fedStatemtents, debug)
            )
        if "BuyTripleWitching" in Config.strats:
            self.AddAlpha(BuyTripleWitching(self.SPX500USD, debug))
        if "WindowDressing" in Config.strats:
            self.AddAlpha(WindowDressing(self.SPX500USD, debug))
        if "SellTripleWitching" in Config.strats:
            self.AddAlpha(SellTripleWitching(self.US30USD, debug))
        # if "ShortSuperstar" in Config.strats: self.AddAlpha(ShortSuperstar(self.DE30EUR,debug))
        if "TaxGameLONG" in Config.strats:
            self.AddAlpha(TaxGameLONG(self.EURUSD, debug))
        if "TaxGameSHORT" in Config.strats:
            self.AddAlpha(TaxGameSHORT(self.EURUSD, debug))
        if "XMasRally" in Config.strats:
            self.AddAlpha(XMasRally(self.SPX500USD, debug))

    def initializeAlphasInUse(self):
        for alpha in Config.strats:
            os.makedirs(os.path.join(Config.AlphasInUse, alpha), exist_ok=True)

    def getStrategyStopLosses(self):
        return {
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


class SimpleExecutionModel(ExecutionModel):
    """Execution model that submits orders while the current market price is more favorable that the current volume weighted average price."""

    def __init__(self):
        """Initializes a new instance of the SimpleExecutionModel class"""
        self.targetsCollection = PortfolioTargetCollection()
        self.symbolData = {}

        # Gets or sets the maximum order quantity as a percentage of the current bar's volume.
        # This defaults to 0.01m = 1%. For example, if the current bar's volume is 100,
        # then the maximum order size would equal 1 share.
        self.MaximumOrderQuantityPercentVolume = 0.01

    def Execute(self, algorithm, targets: List[Target]):
        """Executes market orders if the standard deviation of price is more
       than the configured number of deviations in the favorable direction.
       Args:
           algorithm: The algorithm instance
           targets: The portfolio targets"""

        # update the complete set of portfolio targets with the new targets
        self.targetsCollection.AddRange(targets)

        # for performance we check count value, OrderByMarginImpact and ClearFulfilled are expensive to call
        if self.targetsCollection.Count > 0:
            for target in self.targetsCollection.OrderByMarginImpact(algorithm):
                # calculate remaining quantity to be ordered
                unorderedQuantity = OrderSizing.GetUnorderedQuantity(algorithm, target)

                if target.Quantity == 0:
                    algorithm.Liquidate(target.Symbol, f"#Liquidated#{target.alpha}")

                else:
                    marketTicket = algorithm.MarketOrder(
                        target.Symbol,
                        unorderedQuantity,
                        False,
                        f"#Entry#{target.alpha}",
                    )
                    algorithm.Debug(f"ENTRYORDER {marketTicket.ToString()}")

                    if marketTicket.Status == OrderStatus.Filled:
                        stopPrice = (
                            marketTicket.AverageFillPrice
                            + np.sign(-1 * unorderedQuantity) * target.stop
                        )

                        try:
                            dec = str(algorithm.Securities[target.Symbol].Close)
                            dec = dec.split(".")[1]
                            n = len(dec)
                        except (IndexError):
                            n = 0

                        stopPrice = round(stopPrice, n)
                        stopMarket = algorithm.StopMarketOrder(
                            target.Symbol,
                            int(-1 * unorderedQuantity),
                            stopPrice,
                            f"#StoppedOut#{target.alpha}",
                        )
                        algorithm.Debug(f"STOPORDER {stopMarket.ToString()}")

            self.targetsCollection.ClearFulfilled(algorithm)
