#!/usr/bin/env python3
"""
Investment Research Agent for Financial Analysis Platform
Provides comprehensive stock analysis, sector comparisons, and investment insights
"""

import logging
import json
import statistics
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from .base_agent import FinancialBaseAgent

logger = logging.getLogger(__name__)

class ResearchAgent(FinancialBaseAgent):
    """
    Conducts comprehensive investment research and analysis
    - Company fundamental analysis with financial health scoring
    - Sector comparison and competitive positioning
    - Technical indicator interpretation and trend analysis
    - Risk-adjusted investment recommendations
    - Market sentiment and analyst consensus integration
    """

    def __init__(self, knowledge_store, financial_db):
        """Initialize Research Agent with financial analysis capabilities"""
        super().__init__(knowledge_store, financial_db, agent_type="research_agent")

        # Research analysis parameters
        self.fundamental_weights = {
            'financial_health': 0.35,
            'valuation': 0.25,
            'growth_potential': 0.20,
            'technical_momentum': 0.20
        }

        logger.info("Research Agent initialized with comprehensive analysis framework")

    def analyze_stock(self, ticker: str, client_context: Dict = None,
                     analysis_depth: str = "comprehensive") -> Dict[str, Any]:
        """
        Perform comprehensive stock analysis with AI-powered insights

        Args:
            ticker: Stock symbol to analyze
            client_context: Client risk profile and preferences
            analysis_depth: 'basic', 'standard', or 'comprehensive'

        Returns:
            Comprehensive analysis results with recommendations
        """
        try:
            # Input validation
            is_valid, errors = self._validate_financial_input(['ticker'], {'ticker': ticker})
            if not is_valid:
                return {'error': f"Invalid input: {', '.join(errors)}"}

            ticker = ticker.upper().strip()

            # Get comprehensive financial data
            stock_data = self._get_stock_fundamentals(ticker)
            if not stock_data:
                return {'error': f"No data found for ticker {ticker}"}

            market_data = self._get_market_data(ticker)
            sector_data = self._get_sector_analysis(stock_data.get('sector', ''))

            # Perform multi-dimensional analysis
            fundamental_analysis = self._analyze_fundamentals(stock_data)
            technical_analysis = self._analyze_technical_indicators(market_data) if market_data else {}
            valuation_analysis = self._analyze_valuation(stock_data, sector_data)
            risk_analysis = self._analyze_investment_risk(stock_data, market_data)

            # Generate AI-powered investment insight
            ai_insight = self._generate_investment_insight(
                ticker, stock_data, fundamental_analysis,
                technical_analysis, valuation_analysis,
                risk_analysis, client_context
            )

            # Extract structured metrics from AI analysis
            extracted_metrics = self._extract_financial_metrics(ai_insight, ticker)

            # Calculate overall investment score
            investment_score = self._calculate_investment_score(
                fundamental_analysis, technical_analysis,
                valuation_analysis, risk_analysis
            )

            # Generate final recommendation
            recommendation = self._generate_investment_recommendation(
                investment_score, risk_analysis, client_context
            )

            # Compile comprehensive analysis results
            analysis_results = {
                'ticker': ticker,
                'company_name': stock_data.get('company_name', ticker),
                'sector': stock_data.get('sector', 'Unknown'),
                'analysis_timestamp': datetime.now().isoformat(),
                'investment_score': investment_score,
                'recommendation': recommendation,
                'fundamental_analysis': fundamental_analysis,
                'technical_analysis': technical_analysis,
                'valuation_analysis': valuation_analysis,
                'risk_analysis': risk_analysis,
                'sector_comparison': sector_data,
                'ai_insight': ai_insight,
                'extracted_metrics': extracted_metrics,
                'data_sources': ['financial_database', 'market_data', 'ai_analysis']
            }

            # Log research interaction for compliance
            self._log_financial_interaction(
                advisor_id=client_context.get('advisor_id', 'system') if client_context else 'system',
                client_id=client_context.get('client_id', 'anonymous') if client_context else 'anonymous',
                interaction_type='stock_research',
                input_data={'ticker': ticker, 'analysis_depth': analysis_depth},
                output_data=analysis_results
            )

            return self._format_financial_response(analysis_results)

        except Exception as e:
            logger.error(f"Stock analysis failed for {ticker}: {str(e)}")
            return {
                'error': f"Analysis failed: {str(e)}",
                'ticker': ticker,
                'fallback_recommendation': 'Unable to analyze - consult financial advisor'
            }

    def _get_stock_fundamentals(self, ticker: str) -> Optional[Dict]:
        """Retrieve fundamental stock data from financial database"""
        try:
            query = """
            SELECT ticker, company_name, sector, industry, market_cap, pe_ratio,
                   dividend_yield, beta, price_to_book, debt_to_equity, roe,
                   profit_margin, description, exchange
            FROM stocks
            WHERE ticker = ?
            """
            result = self.financial_db.execute_query(query, [ticker])

            if result and len(result) > 0:
                return dict(result[0])
            return None

        except Exception as e:
            logger.error(f"Failed to get stock fundamentals for {ticker}: {str(e)}")
            return None

    def _get_market_data(self, ticker: str, days: int = 30) -> Optional[Dict]:
        """Retrieve recent market data and technical indicators"""
        try:
            query = """
            SELECT ticker, date, close_price, volume, rsi, moving_avg_50,
                   moving_avg_200, bollinger_upper, bollinger_lower, macd
            FROM market_data
            WHERE ticker = ?
            ORDER BY date DESC
            LIMIT ?
            """
            results = self.financial_db.execute_query(query, [ticker, days])

            if not results:
                return None

            # Process market data for analysis
            market_data = {
                'current_price': results[0]['close_price'] if results else None,
                'price_history': [row['close_price'] for row in results],
                'volume_history': [row['volume'] for row in results],
                'technical_indicators': {
                    'rsi': results[0]['rsi'] if results else None,
                    'moving_avg_50': results[0]['moving_avg_50'] if results else None,
                    'moving_avg_200': results[0]['moving_avg_200'] if results else None,
                    'macd': results[0]['macd'] if results else None
                },
                'latest_date': results[0]['date'] if results else None
            }

            return market_data

        except Exception as e:
            logger.error(f"Failed to get market data for {ticker}: {str(e)}")
            return None

    def _get_sector_analysis(self, sector: str) -> Dict:
        """Get sector performance and comparison data"""
        try:
            if not sector:
                return {'sector': 'Unknown', 'comparison_available': False}

            query = """
            SELECT AVG(pe_ratio) as avg_pe, AVG(dividend_yield) as avg_dividend,
                   AVG(beta) as avg_beta, AVG(roe) as avg_roe, COUNT(*) as sector_size
            FROM stocks
            WHERE sector = ? AND pe_ratio IS NOT NULL
            """
            result = self.financial_db.execute_query(query, [sector])

            if result and len(result) > 0:
                sector_stats = dict(result[0])
                return {
                    'sector': sector,
                    'sector_averages': sector_stats,
                    'comparison_available': True
                }

            return {'sector': sector, 'comparison_available': False}

        except Exception as e:
            logger.error(f"Failed to get sector analysis for {sector}: {str(e)}")
            return {'sector': sector, 'comparison_available': False}

    def _analyze_fundamentals(self, stock_data: Dict) -> Dict:
        """Analyze fundamental financial health and metrics"""
        try:
            analysis = {
                'financial_health_score': 0,
                'strengths': [],
                'concerns': [],
                'key_metrics': {}
            }

            # Evaluate financial health indicators
            pe_ratio = stock_data.get('pe_ratio')
            roe = stock_data.get('roe')
            debt_to_equity = stock_data.get('debt_to_equity')
            profit_margin = stock_data.get('profit_margin')

            score = 5  # Start with neutral score

            # P/E Ratio Analysis
            if pe_ratio:
                analysis['key_metrics']['pe_ratio'] = pe_ratio
                if 10 <= pe_ratio <= 25:
                    score += 1
                    analysis['strengths'].append("Reasonable P/E ratio indicates balanced valuation")
                elif pe_ratio > 30:
                    score -= 1
                    analysis['concerns'].append("High P/E ratio may indicate overvaluation")
                elif pe_ratio < 5:
                    analysis['concerns'].append("Very low P/E ratio may indicate underlying issues")

            # Return on Equity Analysis
            if roe:
                analysis['key_metrics']['roe'] = roe
                if roe > 0.15:  # 15%+
                    score += 1
                    analysis['strengths'].append("Strong Return on Equity shows efficient management")
                elif roe < 0.05:  # Less than 5%
                    score -= 1
                    analysis['concerns'].append("Low Return on Equity indicates poor profitability")

            # Debt Analysis
            if debt_to_equity:
                analysis['key_metrics']['debt_to_equity'] = debt_to_equity
                if debt_to_equity < 0.5:
                    score += 1
                    analysis['strengths'].append("Low debt-to-equity ratio indicates financial stability")
                elif debt_to_equity > 2.0:
                    score -= 1
                    analysis['concerns'].append("High debt levels may pose financial risk")

            # Profitability Analysis
            if profit_margin:
                analysis['key_metrics']['profit_margin'] = profit_margin
                if profit_margin > 0.15:  # 15%+
                    score += 1
                    analysis['strengths'].append("Strong profit margins show competitive advantage")
                elif profit_margin < 0.05:  # Less than 5%
                    score -= 1
                    analysis['concerns'].append("Low profit margins indicate pricing pressure")

            analysis['financial_health_score'] = max(1, min(10, score))

            return analysis

        except Exception as e:
            logger.error(f"Fundamental analysis failed: {str(e)}")
            return {'financial_health_score': 5, 'strengths': [], 'concerns': [], 'key_metrics': {}}

    def _analyze_technical_indicators(self, market_data: Dict) -> Dict:
        """Analyze technical indicators and price momentum"""
        try:
            if not market_data or not market_data.get('price_history'):
                return {'technical_score': 5, 'momentum': 'neutral', 'signals': []}

            analysis = {
                'technical_score': 5,
                'momentum': 'neutral',
                'signals': [],
                'price_trend': 'sideways'
            }

            price_history = market_data['price_history']
            current_price = price_history[0] if price_history else None
            indicators = market_data.get('technical_indicators', {})

            score = 5

            # RSI Analysis
            rsi = indicators.get('rsi')
            if rsi:
                if rsi < 30:
                    score += 1
                    analysis['signals'].append("RSI indicates oversold condition - potential buying opportunity")
                elif rsi > 70:
                    score -= 1
                    analysis['signals'].append("RSI indicates overbought condition - potential selling signal")
                else:
                    analysis['signals'].append("RSI in neutral range")

            # Moving Average Analysis
            ma_50 = indicators.get('moving_avg_50')
            ma_200 = indicators.get('moving_avg_200')

            if current_price and ma_50 and ma_200:
                if current_price > ma_50 > ma_200:
                    score += 1
                    analysis['momentum'] = 'bullish'
                    analysis['price_trend'] = 'uptrend'
                    analysis['signals'].append("Price above both 50-day and 200-day moving averages - strong uptrend")
                elif current_price < ma_50 < ma_200:
                    score -= 1
                    analysis['momentum'] = 'bearish'
                    analysis['price_trend'] = 'downtrend'
                    analysis['signals'].append("Price below both moving averages - downtrend confirmed")

            # Price momentum calculation
            if len(price_history) >= 5:
                recent_change = (price_history[0] - price_history[4]) / price_history[4]
                if recent_change > 0.05:  # 5%+ gain
                    score += 1
                    analysis['signals'].append("Strong recent price momentum")
                elif recent_change < -0.05:  # 5%+ loss
                    score -= 1
                    analysis['signals'].append("Negative recent price momentum")

            analysis['technical_score'] = max(1, min(10, score))

            return analysis

        except Exception as e:
            logger.error(f"Technical analysis failed: {str(e)}")
            return {'technical_score': 5, 'momentum': 'neutral', 'signals': []}

    def _analyze_valuation(self, stock_data: Dict, sector_data: Dict) -> Dict:
        """Analyze stock valuation relative to sector and historical norms"""
        try:
            analysis = {
                'valuation_score': 5,
                'relative_valuation': 'fair',
                'valuation_metrics': {},
                'sector_comparison': {}
            }

            pe_ratio = stock_data.get('pe_ratio')
            price_to_book = stock_data.get('price_to_book')

            # Sector comparison if available
            if sector_data.get('comparison_available') and pe_ratio:
                sector_avg_pe = sector_data['sector_averages'].get('avg_pe')
                if sector_avg_pe:
                    pe_vs_sector = pe_ratio / sector_avg_pe
                    analysis['sector_comparison']['pe_vs_sector'] = pe_vs_sector

                    if pe_vs_sector < 0.8:  # 20% below sector average
                        analysis['valuation_score'] += 1
                        analysis['relative_valuation'] = 'undervalued'
                    elif pe_vs_sector > 1.3:  # 30% above sector average
                        analysis['valuation_score'] -= 1
                        analysis['relative_valuation'] = 'overvalued'

            # Absolute valuation assessment
            if pe_ratio:
                analysis['valuation_metrics']['pe_ratio'] = pe_ratio
                if pe_ratio < 15:
                    analysis['valuation_score'] += 1
                elif pe_ratio > 25:
                    analysis['valuation_score'] -= 1

            if price_to_book:
                analysis['valuation_metrics']['price_to_book'] = price_to_book
                if price_to_book < 1.5:
                    analysis['valuation_score'] += 1
                elif price_to_book > 3.0:
                    analysis['valuation_score'] -= 1

            analysis['valuation_score'] = max(1, min(10, analysis['valuation_score']))

            return analysis

        except Exception as e:
            logger.error(f"Valuation analysis failed: {str(e)}")
            return {'valuation_score': 5, 'relative_valuation': 'fair', 'valuation_metrics': {}}

    def _analyze_investment_risk(self, stock_data: Dict, market_data: Dict) -> Dict:
        """Analyze investment risk factors and risk-adjusted metrics"""
        try:
            analysis = {
                'risk_score': 5,  # 1=very low risk, 10=very high risk
                'risk_factors': [],
                'risk_mitigants': [],
                'volatility_assessment': 'moderate'
            }

            beta = stock_data.get('beta')
            debt_to_equity = stock_data.get('debt_to_equity')

            # Beta risk analysis
            if beta:
                if beta > 1.5:
                    analysis['risk_score'] += 2
                    analysis['risk_factors'].append(f"High beta ({beta:.2f}) indicates above-average market sensitivity")
                elif beta < 0.7:
                    analysis['risk_score'] -= 1
                    analysis['risk_mitigants'].append(f"Low beta ({beta:.2f}) indicates lower market risk")
                    analysis['volatility_assessment'] = 'low'
                elif beta > 1.2:
                    analysis['risk_score'] += 1
                    analysis['volatility_assessment'] = 'high'

            # Debt risk analysis
            if debt_to_equity:
                if debt_to_equity > 2.0:
                    analysis['risk_score'] += 1
                    analysis['risk_factors'].append("High debt levels increase financial risk")
                elif debt_to_equity < 0.3:
                    analysis['risk_mitigants'].append("Low debt levels provide financial stability")

            # Market volatility analysis
            if market_data and market_data.get('price_history'):
                prices = market_data['price_history'][-20:]  # Last 20 days
                if len(prices) > 5:
                    returns = [(prices[i] - prices[i+1])/prices[i+1] for i in range(len(prices)-1)]
                    volatility = statistics.stdev(returns) if len(returns) > 1 else 0

                    if volatility > 0.03:  # 3%+ daily volatility
                        analysis['risk_score'] += 1
                        analysis['risk_factors'].append("High recent price volatility")
                        analysis['volatility_assessment'] = 'high'
                    elif volatility < 0.01:  # Less than 1% daily volatility
                        analysis['risk_mitigants'].append("Low price volatility")
                        analysis['volatility_assessment'] = 'low'

            analysis['risk_score'] = max(1, min(10, analysis['risk_score']))

            return analysis

        except Exception as e:
            logger.error(f"Risk analysis failed: {str(e)}")
            return {'risk_score': 5, 'risk_factors': [], 'risk_mitigants': []}

    def _generate_investment_insight(self, ticker: str, stock_data: Dict,
                                   fundamental: Dict, technical: Dict,
                                   valuation: Dict, risk: Dict,
                                   client_context: Dict = None) -> str:
        """Generate AI-powered investment insight and recommendation"""
        try:
            # Create comprehensive analysis prompt
            prompt = self._create_financial_system_prompt(f"""
You are analyzing {ticker} ({stock_data.get('company_name', ticker)}) for investment recommendation.

COMPANY OVERVIEW:
- Sector: {stock_data.get('sector', 'Unknown')}
- Market Cap: ${stock_data.get('market_cap', 'N/A')}
- Description: {stock_data.get('description', 'No description available')[:200]}

FUNDAMENTAL ANALYSIS:
- Financial Health Score: {fundamental.get('financial_health_score', 'N/A')}/10
- Key Strengths: {', '.join(fundamental.get('strengths', []))}
- Concerns: {', '.join(fundamental.get('concerns', []))}
- P/E Ratio: {stock_data.get('pe_ratio', 'N/A')}
- ROE: {stock_data.get('roe', 'N/A')}
- Debt/Equity: {stock_data.get('debt_to_equity', 'N/A')}

TECHNICAL ANALYSIS:
- Technical Score: {technical.get('technical_score', 'N/A')}/10
- Momentum: {technical.get('momentum', 'neutral')}
- Price Trend: {technical.get('price_trend', 'sideways')}
- Key Signals: {', '.join(technical.get('signals', []))}

VALUATION ANALYSIS:
- Valuation Score: {valuation.get('valuation_score', 'N/A')}/10
- Relative Valuation: {valuation.get('relative_valuation', 'fair')}

RISK ANALYSIS:
- Risk Score: {risk.get('risk_score', 'N/A')}/10
- Risk Factors: {', '.join(risk.get('risk_factors', []))}
- Risk Mitigants: {', '.join(risk.get('risk_mitigants', []))}

CLIENT CONTEXT: {json.dumps(client_context) if client_context else 'No specific client context provided'}

Provide a comprehensive investment analysis covering:
1. Overall investment thesis and recommendation (Buy/Hold/Sell)
2. Key investment highlights and competitive advantages
3. Primary risks and concerns to monitor
4. Target price range and investment horizon
5. Suitability for different investor profiles
6. Key catalysts and events to watch

Be specific, objective, and provide actionable insights based on the data provided.
""")

            return self._generate_financial_response(
                prompt,
                client_context=client_context,
                financial_data={
                    'ticker': ticker,
                    'analysis_scores': {
                        'fundamental': fundamental.get('financial_health_score'),
                        'technical': technical.get('technical_score'),
                        'valuation': valuation.get('valuation_score'),
                        'risk': risk.get('risk_score')
                    }
                }
            )

        except Exception as e:
            logger.error(f"Failed to generate investment insight: {str(e)}")
            return f"Unable to generate detailed analysis for {ticker}. Please consult with a financial advisor for investment guidance."

    def _calculate_investment_score(self, fundamental: Dict, technical: Dict,
                                  valuation: Dict, risk: Dict) -> float:
        """Calculate overall investment score using weighted factors"""
        try:
            scores = {
                'fundamental': fundamental.get('financial_health_score', 5),
                'technical': technical.get('technical_score', 5),
                'valuation': valuation.get('valuation_score', 5),
                'risk': 10 - risk.get('risk_score', 5)  # Invert risk score
            }

            # Weight the scores
            weighted_score = (
                scores['fundamental'] * 0.35 +
                scores['technical'] * 0.25 +
                scores['valuation'] * 0.25 +
                scores['risk'] * 0.15
            )

            return round(weighted_score, 2)

        except Exception as e:
            logger.error(f"Failed to calculate investment score: {str(e)}")
            return 5.0

    def _generate_investment_recommendation(self, investment_score: float,
                                          risk_analysis: Dict,
                                          client_context: Dict = None) -> Dict:
        """Generate structured investment recommendation"""
        try:
            # Determine recommendation based on score
            if investment_score >= 7.5:
                action = "Strong Buy"
                confidence = "High"
            elif investment_score >= 6.5:
                action = "Buy"
                confidence = "Moderate"
            elif investment_score >= 5.5:
                action = "Hold"
                confidence = "Moderate"
            elif investment_score >= 4.5:
                action = "Weak Hold"
                confidence = "Low"
            else:
                action = "Sell"
                confidence = "Moderate"

            # Adjust for client risk tolerance
            client_risk = client_context.get('risk_tolerance', 'moderate') if client_context else 'moderate'
            investment_risk = risk_analysis.get('risk_score', 5)

            suitability_check = self._assess_investment_suitability(
                {'risk_score': investment_risk},
                {'risk_tolerance': client_risk}
            )

            recommendation = {
                'action': action,
                'confidence_level': confidence,
                'investment_score': investment_score,
                'suitability': suitability_check,
                'risk_assessment': risk_analysis.get('volatility_assessment', 'moderate'),
                'time_horizon': self._suggest_time_horizon(investment_score, investment_risk),
                'key_considerations': self._get_key_considerations(investment_score, risk_analysis)
            }

            return recommendation

        except Exception as e:
            logger.error(f"Failed to generate recommendation: {str(e)}")
            return {
                'action': 'Hold',
                'confidence_level': 'Low',
                'investment_score': 5.0,
                'note': 'Unable to generate detailed recommendation - consult advisor'
            }

    def _suggest_time_horizon(self, investment_score: float, risk_score: float) -> str:
        """Suggest appropriate investment time horizon"""
        if investment_score >= 7 and risk_score <= 6:
            return "Long-term (2-5 years)"
        elif investment_score >= 6:
            return "Medium-term (1-3 years)"
        elif investment_score >= 5:
            return "Short to medium-term (6 months - 2 years)"
        else:
            return "Short-term only or avoid"

    def _get_key_considerations(self, investment_score: float, risk_analysis: Dict) -> List[str]:
        """Generate key considerations for the investment"""
        considerations = []

        if investment_score >= 7:
            considerations.append("Strong fundamentals support long-term growth potential")
        elif investment_score <= 4:
            considerations.append("Weak fundamentals suggest caution")

        if risk_analysis.get('risk_score', 5) >= 7:
            considerations.append("High volatility requires close monitoring")

        risk_factors = risk_analysis.get('risk_factors', [])
        if risk_factors:
            considerations.extend(risk_factors[:2])  # Add top 2 risk factors

        if not considerations:
            considerations.append("Standard due diligence and monitoring recommended")

        return considerations
