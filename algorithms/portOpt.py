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
        
        #weight constraints
        self.Wvector = np.ones(self.assetnum) / self.assetnum
        self.bound = tuple((0,1) for _ in range(self.assetnum))
        
    #equation functions
    def portVariance(self, weights):
        return float(weights @ self.cov @ weights)
    
    def portReturn(self, weights):
        return float(weights @ self.meanReturns)
    
    def portVolatility(self, weights):
        return float(np.sqrt(self.portVariance(weights)))
    
    def portMinimize(self):
        constraint = ({'type': 'eq', 'fun':lambda w:np.sum(w) -1})
        result = minimize(self.portVolatility, x0=self.Wvector, method="SLSQP", bounds=self.bound, constraints = constraint)
        return np.round(result.x, 4)
    
    def sharpeRatio(self, weights):
        return float((self.portReturn(weights) - self.rfRate) / (self.portVolatility(weights)))
    
    def maxSharpe(self):
        constraint = ({'type': 'eq', 'fun':lambda w:np.sum(w)-1})
        result = minimize(lambda w:-self.sharpeRatio(w), x0=self.Wvector, method = "SLSQP", bounds = self.bound, constraints = constraint)
        return np.round(result.x, 4)
    
    #article code/ final calculations
    def simulate_portfolios(self, n_pf=100000):
        self.assetnum = len(self.meanReturns)
        weights = np.random.dirichlet(np.ones(self.assetnum), n_pf)
        returns = weights @ self.meanReturns
        vol = np.sqrt(np.einsum('ij,jk,ik->i', weights, self.cov, weights))
        sharpe = (returns - self.rfRate) / vol
        return pd.DataFrame({
            "Return": returns,
            "Volatility": vol,
            "Sharpe": sharpe
        }), weights
    
    def effFront(self, points=50):
        minReturn = self.portReturn(self.portMinimize())
        maxReturn = float(np.max(self.meanReturns))
        targetReturn = np.linspace(minReturn, maxReturn, points)
        frontier = []
        for t in targetReturn:
            constraint = ({'type': 'eq', 'fun':lambda w:np.sum(w) -1}, {'type': 'eq', 'fun': lambda w, target=t: self.portReturn(w) - target})
            result = minimize(self.portVolatility, x0=self.Wvector, method="SLSQP", bounds=self.bound, constraints = constraint)
            w = result.x
            frontier.append({'Return': self.portReturn(w), 'Volatility': self.portVolatility(w), 'Sharpe': self.sharpeRatio(w)})
        return pd.DataFrame(frontier)
