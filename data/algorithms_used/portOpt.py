#imports
import pandas as pd
from pathlib import Path
import numpy as np
from scipy.optimize import minimize

class portOpt:
    def __init__(self, riskfreeRate):
        #file path imports for readability
        covariance = pd.read_csv(Path.cwd()/ "data" / "covariance_matrix.csv")
        correlation = pd.read_csv(Path.cwd()/ "data" / "correlation_matrix.csv")
        returns = pd.read_csv(Path.cwd()/"data" / "daily_returns.csv", index_col = 0)
        #stored variables
        self.tiker = covariance.columns[1:].to_list()
        self.cov = covariance.iloc[:,1:].values
        self.corr = correlation.iloc[:, 1:].values
        self.meanReturns = returns[self.tiker].mean().values*252
        self.assetnum = len(self.tiker)
        self.rfRate = riskfreeRate
    #equation functions
    def portVariance(self, weights):
        return float(weights @ self.cov @ weights)
    def portReturn(self, weights):
        return float(weights @ self.meanReturns)
test = portOpt(.05)
print(test.meanReturns)
