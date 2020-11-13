class GoldenRulesRiskManagementModel(RiskManagementModel):

    def __init__(self, openPositions, positionRisk):
        self.openPositions = openPositions
        self.positionRisk = -positionRisk

    def ManageRisk(self, algorithm, targets):
        targets = []
        for kvp in algorithm.Securities:
            security = kvp.Value

            if not security.Invested:
                continue
            
            pnl = security.Holdings.UnrealizedProfitPercent
            
            if pnl < self.positionRisk:
                # liquidate
                targets.append(PortfolioTarget(security.Symbol, 0))

                self.openPositions[kvp.Key].Strategy = ""
                self.openPositions[kvp.Key].Quantity = 0



        return targets
