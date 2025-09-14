#!/usr/bin/env python3
"""
Flask API for Financial Services AI Investment Research Platform
Provides endpoints for stock analysis, portfolio management, and investment research
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import logging
import os
import sys
from datetime import datetime

# Add the backend directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our financial components
from database.financial_db_manager import FinancialDataManager
from database.chromadb_manager import FinancialKnowledgeStore
from agents.research_agent import ResearchAgent

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Global variables for our financial system components
financial_db = None
knowledge_store = None
research_agent = None

def initialize_financial_system():
    """Initialize all financial system components"""
    global financial_db, knowledge_store, research_agent

    try:
        # Initialize financial database
        financial_db = FinancialDataManager('./database/financial_data.db')
        logger.info("Financial database initialized successfully")

        # Initialize knowledge store (ChromaDB for RAG)
        knowledge_store = FinancialKnowledgeStore()
        logger.info("Knowledge store initialized successfully")

        # Initialize research agent
        research_agent = ResearchAgent(knowledge_store, financial_db)
        logger.info("Research agent initialized successfully")

        return True

    except Exception as e:
        logger.error(f"Failed to initialize financial system: {str(e)}")
        return False

# Initialize the financial system on startup
if not initialize_financial_system():
    logger.error("Failed to initialize financial system - some endpoints may not work")

@app.route('/')
def health_check():
    """Basic health check endpoint"""
    return jsonify({
        'status': 'running',
        'message': 'Financial Services AI Investment Research Platform API',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/api/health')
def detailed_health_check():
    """Detailed health check for all system components"""
    try:
        health_status = {
            'api': True,
            'database': financial_db.health_check() if financial_db else False,
            'knowledge_store': knowledge_store.health_check() if knowledge_store else False,
            'research_agent': research_agent.health_check() if research_agent else False,
            'timestamp': datetime.now().isoformat()
        }

        overall_status = all(health_status.values())

        return jsonify({
            'status': 'healthy' if overall_status else 'degraded',
            'components': health_status
        }), 200 if overall_status else 503

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': f"Health check failed: {str(e)}"
        }), 500

@app.route('/api/research/analyze', methods=['POST'])
def analyze_stock():
    """
    Analyze a stock using the ResearchAgent

    Expected JSON payload:
    {
        "ticker": "AAPL",
        "analysis_depth": "comprehensive",  // optional: basic, standard, comprehensive
        "client_context": {                 // optional
            "advisor_id": "advisor123",
            "client_id": "client456",
            "risk_tolerance": "moderate"
        }
    }
    """
    try:
        if not research_agent:
            return jsonify({
                'error': 'Research agent not available',
                'message': 'System initialization failed'
            }), 503

        # Parse request data
        data = request.get_json()
        if not data:
            return jsonify({
                'error': 'Invalid request',
                'message': 'JSON payload required'
            }), 400

        ticker = data.get('ticker')
        if not ticker:
            return jsonify({
                'error': 'Missing ticker',
                'message': 'Ticker symbol is required'
            }), 400

        analysis_depth = data.get('analysis_depth', 'comprehensive')
        client_context = data.get('client_context', {})

        # Add request metadata to client context
        client_context.update({
            'request_timestamp': datetime.now().isoformat(),
            'api_version': '1.0.0'
        })

        logger.info(f"Starting stock analysis for {ticker}")

        # Perform stock analysis
        analysis_result = research_agent.analyze_stock(
            ticker=ticker,
            client_context=client_context,
            analysis_depth=analysis_depth
        )

        # Check if analysis was successful
        if 'error' in analysis_result:
            logger.warning(f"Stock analysis failed for {ticker}: {analysis_result['error']}")
            return jsonify(analysis_result), 400

        logger.info(f"Stock analysis completed successfully for {ticker}")

        return jsonify({
            'success': True,
            'data': analysis_result,
            'meta': {
                'ticker': ticker,
                'analysis_depth': analysis_depth,
                'timestamp': datetime.now().isoformat()
            }
        })

    except Exception as e:
        logger.error(f"Stock analysis endpoint failed: {str(e)}")
        return jsonify({
            'error': 'Analysis failed',
            'message': f"Internal server error: {str(e)}"
        }), 500

@app.route('/api/research/quick-insight', methods=['POST'])
def get_quick_insight():
    """
    Get a quick investment insight for a stock

    Expected JSON payload:
    {
        "ticker": "AAPL",
        "question": "Is this a good buy right now?"
    }
    """
    try:
        if not research_agent:
            return jsonify({
                'error': 'Research agent not available'
            }), 503

        data = request.get_json()
        if not data or not data.get('ticker'):
            return jsonify({
                'error': 'Ticker required'
            }), 400

        ticker = data.get('ticker')
        question = data.get('question', f"Should I invest in {ticker}?")

        # Get basic stock analysis
        analysis_result = research_agent.analyze_stock(
            ticker=ticker,
            analysis_depth='basic'
        )

        if 'error' in analysis_result:
            return jsonify(analysis_result), 400

        # Extract key insights for quick response
        analysis_data = analysis_result.get('analysis', {})
        recommendation = analysis_data.get('recommendation', {})

        quick_insight = {
            'ticker': ticker,
            'recommendation': recommendation.get('action', 'Hold'),
            'confidence': recommendation.get('confidence_level', 'Moderate'),
            'investment_score': analysis_data.get('investment_score', 5.0),
            'key_highlights': analysis_data.get('fundamental_analysis', {}).get('strengths', [])[:3],
            'main_concerns': analysis_data.get('fundamental_analysis', {}).get('concerns', [])[:2],
            'ai_summary': analysis_data.get('ai_insight', '')[:300] + '...' if len(analysis_data.get('ai_insight', '')) > 300 else analysis_data.get('ai_insight', ''),
            'timestamp': datetime.now().isoformat()
        }

        return jsonify({
            'success': True,
            'question': question,
            'insight': quick_insight
        })

    except Exception as e:
        logger.error(f"Quick insight endpoint failed: {str(e)}")
        return jsonify({
            'error': 'Failed to get insight',
            'message': str(e)
        }), 500

@app.route('/api/stocks/search', methods=['GET'])
def search_stocks():
    """
    Search for stocks in the database

    Query parameters:
    - q: search query
    - sector: filter by sector
    - limit: maximum results (default 10)
    """
    try:
        if not financial_db:
            return jsonify({'error': 'Database not available'}), 503

        query = request.args.get('q', '')
        sector = request.args.get('sector', '')
        limit = int(request.args.get('limit', 10))

        # Build SQL query
        sql = "SELECT ticker, company_name, sector, market_cap, pe_ratio FROM stocks WHERE 1=1"
        params = []

        if query:
            sql += " AND (ticker LIKE ? OR company_name LIKE ?)"
            params.extend([f"%{query}%", f"%{query}%"])

        if sector:
            sql += " AND sector = ?"
            params.append(sector)

        sql += " ORDER BY market_cap DESC LIMIT ?"
        params.append(limit)

        results = financial_db.execute_query(sql, params)

        stocks = [dict(row) for row in results] if results else []

        return jsonify({
            'success': True,
            'stocks': stocks,
            'count': len(stocks)
        })

    except Exception as e:
        logger.error(f"Stock search failed: {str(e)}")
        return jsonify({
            'error': 'Search failed',
            'message': str(e)
        }), 500

@app.route('/api/research/chat', methods=['POST'])
def research_chat():
    """
    Chat interface for investment research questions

    Expected JSON payload:
    {
        "message": "Tell me about Apple's recent performance",
        "context": {
            "conversation_id": "uuid",
            "advisor_id": "advisor123"
        }
    }
    """
    try:
        if not research_agent:
            return jsonify({'error': 'Research agent not available'}), 503

        data = request.get_json()
        if not data or not data.get('message'):
            return jsonify({'error': 'Message required'}), 400

        message = data.get('message')
        context = data.get('context', {})

        # Simple ticker extraction from message
        import re
        # Look for common ticker patterns: 1-5 uppercase letters, often preceded by "about", "for", etc.
        ticker_pattern = r'\b(?:about|for|on|analyze|analysis of)\s+([A-Z]{1,5})\b'
        ticker_matches = re.findall(ticker_pattern, message.upper())
        
        # If no matches with context, look for standalone tickers
        if not ticker_matches:
            ticker_pattern = r'\b([A-Z]{1,5})\b'
            potential_tickers = re.findall(ticker_pattern, message.upper())
            # Filter out common words that aren't tickers
            common_words = {'THE', 'AND', 'OR', 'BUT', 'FOR', 'NOT', 'YOU', 'ALL', 'CAN', 'HER', 'WAS', 'ONE', 'OUR', 'HAD', 'BUT', 'NOT', 'WHAT', 'ALL', 'WERE', 'WHEN', 'YOUR', 'SAID', 'EACH', 'WHICH', 'THEIR', 'TIME', 'WILL', 'ABOUT', 'IF', 'UP', 'OUT', 'MANY', 'THEN', 'THEM', 'THESE', 'SO', 'SOME', 'HER', 'WOULD', 'MAKE', 'LIKE', 'INTO', 'HIM', 'HAS', 'MORE', 'GO', 'NO', 'WAY', 'COULD', 'MY', 'THAN', 'FIRST', 'BEEN', 'CALL', 'WHO', 'ITS', 'NOW', 'FIND', 'LONG', 'DOWN', 'DAY', 'DID', 'GET', 'COME', 'MADE', 'MAY', 'PART', 'OVER', 'NEW', 'SOUND', 'TAKE', 'ONLY', 'LITTLE', 'WORK', 'KNOW', 'PLACE', 'YEAR', 'LIVE', 'ME', 'BACK', 'GIVE', 'MOST', 'VERY', 'GOOD', 'MAN', 'THINK', 'SAY', 'GREAT', 'WHERE', 'MUCH', 'BEFORE', 'MOVE', 'RIGHT', 'BOY', 'OLD', 'TOO', 'SAME', 'TELL', 'DOES', 'SET', 'THREE', 'WANT', 'AIR', 'WELL', 'ALSO', 'PLAY', 'SMALL', 'END', 'PUT', 'HOME', 'READ', 'HAND', 'PORT', 'LARGE', 'SPELL', 'ADD', 'EVEN', 'LAND', 'HERE', 'MUST', 'BIG', 'HIGH', 'SUCH', 'FOLLOW', 'ACT', 'WHY', 'ASK', 'MEN', 'CHANGE', 'WENT', 'LIGHT', 'KIND', 'OFF', 'NEED', 'HOUSE', 'PICTURE', 'TRY', 'US', 'AGAIN', 'ANIMAL', 'POINT', 'MOTHER', 'WORLD', 'NEAR', 'BUILD', 'SELF', 'EARTH', 'FATHER', 'HEAD', 'STAND', 'OWN', 'PAGE', 'SHOULD', 'COUNTRY', 'FOUND', 'ANSWER', 'SCHOOL', 'GROW', 'STUDY', 'STILL', 'LEARN', 'PLANT', 'COVER', 'FOOD', 'SUN', 'FOUR', 'BETWEEN', 'STATE', 'KEEP', 'EYE', 'NEVER', 'LAST', 'LET', 'THOUGHT', 'CITY', 'TREE', 'CROSS', 'FARM', 'HARD', 'START', 'MIGHT', 'STORY', 'SAW', 'FAR', 'SEA', 'DRAW', 'LEFT', 'LATE', 'RUN', 'DONT', 'WHILE', 'PRESS', 'CLOSE', 'NIGHT', 'REAL', 'LIFE', 'FEW', 'NORTH', 'OPEN', 'SEEM', 'TOGETHER', 'NEXT', 'WHITE', 'CHILDREN', 'BEGIN', 'GOT', 'WALK', 'EXAMPLE', 'EASE', 'PAPER', 'GROUP', 'ALWAYS', 'MUSIC', 'THOSE', 'BOTH', 'MARK', 'OFTEN', 'LETTER', 'UNTIL', 'MILE', 'RIVER', 'CAR', 'FEET', 'CARE', 'SECOND', 'BOOK', 'CARRY', 'TOOK', 'SCIENCE', 'EAT', 'ROOM', 'FRIEND', 'BEGAN', 'IDEA', 'FISH', 'MOUNTAIN', 'STOP', 'ONCE', 'BASE', 'HEAR', 'HORSE', 'CUT', 'SURE', 'WATCH', 'COLOR', 'FACE', 'WOOD', 'MAIN', 'ENOUGH', 'PLAIN', 'GIRL', 'USUAL', 'YOUNG', 'READY', 'ABOVE', 'EVER', 'RED', 'LIST', 'THOUGH', 'FEEL', 'TALK', 'BIRD', 'SOON', 'BODY', 'DOG', 'FAMILY', 'DIRECT', 'POSE', 'LEAVE', 'SONG', 'MEASURE', 'DOOR', 'PRODUCT', 'BLACK', 'SHORT', 'NUMERAL', 'CLASS', 'WIND', 'QUESTION', 'HAPPEN', 'COMPLETE', 'SHIP', 'AREA', 'HALF', 'ROCK', 'ORDER', 'FIRE', 'SOUTH', 'PROBLEM', 'PIECE', 'TOLD', 'KNEW', 'PASS', 'SINCE', 'TOP', 'WHOLE', 'KING', 'SPACE', 'HEARD', 'BEST', 'HOUR', 'BETTER', 'DURING', 'HUNDRED', 'FIVE', 'REMEMBER', 'STEP', 'EARLY', 'HOLD', 'WEST', 'GROUND', 'INTEREST', 'REACH', 'FAST', 'VERB', 'SING', 'LISTEN', 'SIX', 'TABLE', 'TRAVEL', 'LESS', 'MORNING', 'TEN', 'SIMPLE', 'SEVERAL', 'VOWEL', 'TOWARD', 'WAR', 'LAY', 'AGAINST', 'PATTERN', 'SLOW', 'CENTER', 'LOVE', 'PERSON', 'MONEY', 'SERVE', 'APPEAR', 'ROAD', 'MAP', 'RAIN', 'RULE', 'GOVERN', 'PULL', 'COLD', 'NOTICE', 'VOICE', 'UNIT', 'POWER', 'TOWN', 'FINE', 'CERTAIN', 'FLY', 'FALL', 'LEAD', 'CRY', 'DARK', 'MACHINE', 'NOTE', 'WAIT', 'PLAN', 'FIGURE', 'STAR', 'BOX', 'NOUN', 'FIELD', 'REST', 'CORRECT', 'ABLE', 'POUND', 'DONE', 'BEAUTY', 'DRIVE', 'STOOD', 'CONTAIN', 'FRONT', 'TEACH', 'WEEK', 'FINAL', 'GAVE', 'GREEN', 'OH', 'QUICK', 'DEVELOP', 'OCEAN', 'WARM', 'FREE', 'MINUTE', 'STRONG', 'SPECIAL', 'MIND', 'BEHIND', 'CLEAR', 'TAIL', 'PRODUCE', 'FACT', 'STREET', 'INCH', 'MULTIPLY', 'NOTHING', 'COURSE', 'STAY', 'WHEEL', 'FULL', 'FORCE', 'BLUE', 'OBJECT', 'DECIDE', 'SURFACE', 'DEEP', 'MOON', 'ISLAND', 'FOOT', 'SYSTEM', 'BUSY', 'TEST', 'RECORD', 'BOAT', 'COMMON', 'GOLD', 'POSSIBLE', 'PLANE', 'STEAD', 'DRY', 'WONDER', 'LAUGH', 'THOUSAND', 'AGO', 'RAN', 'CHECK', 'GAME', 'SHAPE', 'EQUATE', 'MISS', 'BROUGHT', 'HEAT', 'SNOW', 'TIRE', 'BRING', 'YES', 'DISTANT', 'FILL', 'EAST', 'PAINT', 'LANGUAGE', 'AMONG'}
            ticker_matches = [ticker for ticker in potential_tickers if ticker not in common_words]

        response_data = {
            'message': message,
            'response': '',
            'timestamp': datetime.now().isoformat(),
            'suggestions': []
        }

        # If we found potential tickers, analyze them
        if ticker_matches:
            ticker = ticker_matches[0]  # Use first found ticker

            # Check if ticker exists in database
            stock_check = financial_db.execute_query(
                "SELECT ticker, company_name FROM stocks WHERE ticker = ?",
                [ticker]
            )

            if stock_check:
                # Get analysis for the stock
                analysis = research_agent.analyze_stock(ticker, context, 'basic')

                if 'error' not in analysis:
                    analysis_data = analysis.get('analysis', {})
                    ai_insight = analysis_data.get('ai_insight', '')

                    response_data['response'] = ai_insight
                    response_data['ticker_analyzed'] = ticker
                    response_data['company_name'] = stock_check[0]['company_name']
                else:
                    response_data['response'] = f"I found the ticker {ticker} in your message, but I couldn't analyze it: {analysis.get('error', 'Unknown error')}"
            else:
                response_data['response'] = f"I noticed you mentioned {ticker}, but I don't have data for that ticker. Please check the symbol and try again."
        else:
            # General investment research response
            response_data['response'] = (
                "I'm here to help with investment research and analysis. "
                "You can ask me about specific stocks by mentioning their ticker symbols (like AAPL, GOOGL, MSFT), "
                "or ask general questions about investment strategies, market analysis, or financial metrics. "
                "What would you like to know?"
            )
            response_data['suggestions'] = [
                "Analyze AAPL stock",
                "What's the market outlook?",
                "Compare tech sector stocks",
                "Explain P/E ratios"
            ]

        return jsonify({
            'success': True,
            'data': response_data
        })

    except Exception as e:
        logger.error(f"Research chat failed: {str(e)}")
        return jsonify({
            'error': 'Chat failed',
            'message': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested endpoint does not exist'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {str(error)}")
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500

if __name__ == '__main__':
    # Check for required environment variables
    if not os.getenv('GOOGLE_API_KEY'):
        logger.warning("GOOGLE_API_KEY not set - AI features may not work")

    logger.info("Starting Financial Services AI Investment Research Platform API")
    app.run(host='0.0.0.0', port=5001, debug=True)
