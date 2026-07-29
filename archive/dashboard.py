from flask import Flask, render_template, jsonify
import json
import os
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio

app = Flask(__name__, template_folder='/Users/andymacmini/Desktop/CQ/templates')

def get_all_stocks():
    try:
        if not os.path.exists('stock_picks.json'):
            return []
        with open('stock_picks.json') as f:
            data = json.load(f)
        all_stocks = []
        for category in ['ftse_100', 's_and_p_500']:
            if category in data and 'stocks' in data[category]:
                all_stocks.extend(data[category]['stocks'])
        return all_stocks
    except:
        return []

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def stats():
    stocks = get_all_stocks()
    if not stocks:
        return jsonify({
            'total_stocks_analyzed': 0,
            'avg_composite_score': 0,
            'highest_score': 0,
            'lowest_score': 0,
            'last_updated': 'No data'
        })
    
    scores = [s['composite_score'] for s in stocks]
    return jsonify({
        'total_stocks_analyzed': len(stocks),
        'avg_composite_score': round(sum(scores) / len(scores), 2),
        'highest_score': max(scores),
        'lowest_score': min(scores),
        'last_updated': 'Just now'
    })

@app.route('/api/top-stocks')
def top_stocks():
    try:
        with open('stock_picks.json') as f:
            data = json.load(f)
        results = {}
        for category in ['ftse_100', 's_and_p_500']:
            if category in data:
                stocks = sorted(data[category]['stocks'], key=lambda x: x['composite_score'], reverse=True)[:5]
                results[category] = stocks
        return jsonify(results)
    except:
        return jsonify({})

@app.route('/api/chart/composite-scores')
def chart_composite():
    stocks = get_all_stocks()
    if not stocks:
        return jsonify({'data': [{'x': [], 'y': [], 'type': 'bar'}], 'layout': {'title': 'No Data'}})
    
    df = pd.DataFrame(stocks).nlargest(10, 'composite_score')
    
    trace = {
        'x': df['ticker'].tolist(),
        'y': df['composite_score'].tolist(),
        'type': 'bar',
        'marker': {'color': df['composite_score'].tolist(), 'colorscale': 'Viridis'}
    }
    
    layout = {
        'title': 'Top 10 Stocks by Score',
        'xaxis': {'title': 'Ticker'},
        'yaxis': {'title': 'Score'},
        'height': 400
    }
    
    return jsonify({'data': [trace], 'layout': layout})

@app.route('/api/chart/score-breakdown')
def chart_breakdown():
    stocks = get_all_stocks()
    if not stocks:
        return jsonify({'data': [], 'layout': {'title': 'No Data'}})
    
    df = pd.DataFrame(stocks).nlargest(10, 'composite_score')
    
    data = [
        {'x': df['ticker'].tolist(), 'y': df['valuation_score'].tolist(), 'name': 'Valuation', 'type': 'bar'},
        {'x': df['ticker'].tolist(), 'y': df['momentum_score'].tolist(), 'name': 'Momentum', 'type': 'bar'},
        {'x': df['ticker'].tolist(), 'y': df['sentiment_score'].tolist(), 'name': 'Sentiment', 'type': 'bar'}
    ]
    
    layout = {
        'title': 'Score Breakdown',
        'barmode': 'group',
        'xaxis': {'title': 'Ticker'},
        'yaxis': {'title': 'Score'},
        'height': 400
    }
    
    return jsonify({'data': data, 'layout': layout})

@app.route('/api/chart/ftse-vs-sp500')
def chart_comparison():
    try:
        with open('stock_picks.json') as f:
            data = json.load(f)
        
        ftse = data.get('ftse_100', {}).get('stocks', [])
        sp500 = data.get('s_and_p_500', {}).get('stocks', [])
        
        trace_data = []
        if ftse:
            trace_data.append({
                'y': [s['composite_score'] for s in ftse],
                'name': 'FTSE 100',
                'type': 'box'
            })
        if sp500:
            trace_data.append({
                'y': [s['composite_score'] for s in sp500],
                'name': 'S&P 500',
                'type': 'box'
            })
        
        layout = {
            'title': 'FTSE 100 vs S&P 500',
            'yaxis': {'title': 'Score'},
            'height': 400
        }
        
        return jsonify({'data': trace_data, 'layout': layout})
    except:
        return jsonify({'data': [], 'layout': {'title': 'Error'}})

@app.route('/api/run-analysis')
def run_analysis():
    try:
        from stock_picker import StockPicker
        picker = StockPicker()
        picker.run_weekly_analysis()
        return jsonify({'status': 'success', 'message': 'Analysis completed'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=False, port=5000, use_reloader=False)
