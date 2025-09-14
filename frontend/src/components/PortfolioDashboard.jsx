import React from 'react';

const PortfolioDashboard = () => {
  const portfolioData = [
    { name: 'AAPL', value: 125000, change: '+2.5%', changeType: 'positive' },
    { name: 'GOOGL', value: 89000, change: '-1.2%', changeType: 'negative' },
    { name: 'MSFT', value: 156000, change: '+3.8%', changeType: 'positive' },
    { name: 'TSLA', value: 78000, change: '+5.2%', changeType: 'positive' },
  ];

  const totalValue = portfolioData.reduce((sum, item) => sum + item.value, 0);

  return (
    <div className="component portfolio-component">
      <h2>📊 Real-Time Portfolio View</h2>
      <div className="portfolio-summary">
        <div className="total-value">
          <span className="label">Total Portfolio Value</span>
          <span className="value">${totalValue.toLocaleString()}</span>
        </div>
        <div className="performance-indicator">
          <span className="performance-label">Today's Performance</span>
          <span className="performance-value positive">+2.1%</span>
        </div>
      </div>
      
      <div className="holdings-grid">
        {portfolioData.map((holding, index) => (
          <div key={index} className="holding-card">
            <div className="holding-header">
              <span className="symbol">{holding.name}</span>
              <span className={`change ${holding.changeType}`}>
                {holding.change}
              </span>
            </div>
            <div className="holding-value">
              ${holding.value.toLocaleString()}
            </div>
            <div className="holding-chart">
              <div className={`chart-bar ${holding.changeType}`}></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default PortfolioDashboard;
