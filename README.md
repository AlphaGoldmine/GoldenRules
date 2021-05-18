# GoldenRules
### Follow the golden rules to dig for gold. It is an *alpha* version - let us explore the gold mine.


--------

![alt tag](https://cdn.quantconnect.com/web/i/20180601-1615-lean-logo-small.png)
=========

[![Build Status](https://travis-ci.org/QuantConnect/Lean.svg?branch=feature%2Fremove-web-socket-4-net)](https://travis-ci.org/QuantConnect/Lean) &nbsp;&nbsp;&nbsp; [![LEAN Forum](https://img.shields.io/badge/debug-LEAN%20Forum-53c82b.svg)](https://www.quantconnect.com/forum) &nbsp;&nbsp;&nbsp; [![Slack Chat](https://img.shields.io/badge/chat-Slack-53c82b.svg)](https://www.quantconnect.com/slack)


----------

## Introduction ##

Lean Engine is an open-source algorithmic trading engine built for easy strategy research, backtesting and live trading. We integrate with common data providers and brokerages so you can quickly deploy algorithmic trading strategies.

The core of the LEAN Engine is written in C#; but it operates seamlessly on Linux, Mac and Windows operating systems. It supports algorithms written in Python 3.6 or C#. Lean drives the web-based algorithmic trading platform [QuantConnect][4].

---------

---------
# Start Debug Container
---------


### TODO's

+ **PortfolioConstructionModel** is very basic, it has to be expanded and optimized. 
  * One of the optimization, which is quite simple, is *StrategyPriority*. It allows the algorithm to choose whether to execute the order by the first signal or to wait until another signal arrives, which has more priority. This way we would be able to stay longer or shorter in the market.
  * Another optimization comes in mind, wich can futher enhance the overall portoflio, is *PositionSizing*. It will decide how much capital to allocate to the given signal/strategy. Can be solved manually, or by implementing ML algorithms.
  * Further optimization will rquire more data, alternative data, more sophisticated ML usage. *BetSizing*, *MarketMicroStructure*, *ImportantEventDatetimes*, *CorrelationMatrix* and *SentimentAnalysis*(News)
  
+ We dont have propper **RiskManager** which will track all the risks mentioned above. And here is also a design question, wether to saperate code into RiskManager and PortfolioConstructionModel or not. Because otherwise PortfolioConstructionModel will become very large.

+ Regarding the overall project. We need to connect this algorithm to the database via Steffens API. So it will be able to get and push data:
  + **MarketData** - for backtesting and other usefull stuff, if we implement this algo localy at some point.
  + **ImportantEventDatetimes** - like FedAnnouncementDates for which we have to create a web scrapper BTW.
  + **TrackRecord** - for analysis and SignalService or other stuff
  + **PortfolioHoldings** - to keep track of open positions and strategies.
  + **AlternativeData** - like *Weather*, *SupplyAndDemanTables* from USDA, *COT* data etc etc... many many important uscases...

+ There is no perticular need to optimize strategies yet. But maybe later, when new components are implemented and ForwardTesting is enabled.

+ Speaking of ForwardTesting. I see a lot of comming issues which i dont know about now, but has to be addressed ASAP later, to get the algorithm running. **How to deal with OpenPositions, OpenOrders as well as the whole process of communication between algorithm and broker is unknown for now!!!**

+ Propper **ErrorHandling** is needed, but will be developed on the job, in order to account for all technical risk.

+ Implement **NotificationSystem** which notfies us about signals, entries, exits etc. via Telegram or Email. The former is more attractive because a tamplate for it exits allready.


[4]: https://www.quantconnect.com/

### Build from Dockerfile locally
docker build -t alphagoldmine/goldenrules .
### Start Docker Container

##### fish shell
docker run --rm --env-file debug.env -v (pwd)/configDebug.json:/Lean/Launcher/bin/Debug/config.json -v (pwd):/Lean/Algorithm.Python --name DEV_ALPHA alphagoldmine/goldenrules


##### bash shell
docker run --rm --env-file debug.env -v $(pwd)/configDebug.json:/Lean/Launcher/bin/Debug/config.json -v $(pwd):/Lean/Algorithm.Python --name DEV_ALPHA alphagoldmine/goldenrules
