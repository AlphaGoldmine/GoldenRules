from QCImports import *
class BasicUniverseSelectionModel(ManualUniverseSelectionModel):
    def __init__(self, algorithm):
        super().__init__(self.SelectCoarse(algorithm))
    
    def SelectCoarse(self, algorithm):
        symbols = []
        cfdsSymbols = [
            "DE30EUR",
            "DE10YBEUR",
            "SPX500USD",
            "US30USD",
            "XAUUSD"
            ]
        
        forexSymbols = [
            "EURUSD"
            ]

        symbols += [algorithm.AddCfd(x) for x in cfdsSymbols]
        symbols += [algorithm.AddForex(x) for x in forexSymbols]
        algorithm.Debug([str(x) for x in symbols])
        return symbols