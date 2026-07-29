import yfinance as yf
import pandas as pd
import json
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class StockPicker:
    def __init__(self, email_config=None):
        self.ftse_100_stocks = ['HSBA.L', 'SHEL.L', 'BP.L', 'AZN.L', 'ULVR.L', 'GSK.L', 'RECI.L', 'SMT.L', 'LLOY.L', 'BARC.L']
        self.sp_500_stocks = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'TSLA', 'META', 'NFLX', 'CRM', 'ADBE']
        self.email_config = email_config
        self.scheduler = BackgroundScheduler()
    
    def get_stock_data(self, ticker):
        try:
            stock = yf.Ticker(ticker)
            hist = stock.history(period='1y')
            info = stock.info
            if hist.empty:
                return None
            current_price = hist['Close'].iloc[-1]
            price_52w_low = hist['Close'].min()
            price_52w_high = hist['Close'].max()
            price_3m_ago = hist['Close'].iloc[-63] if len(hist) > 63 else hist['Close'].iloc[0]
            return {
                'ticker': ticker,
                'current_price': current_price,
                'pe_ratio': info.get('trailingPE', 0),
                'pb_ratio': info.get('priceToBook', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'price_52w_low': price_52w_low,
                'price_52w_high': price_52w_high,
                'price_3m_ago': price_3m_ago,
                'market_cap': info.get('marketCap', 0)
            }
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")
            return None
    
    def score_stock(self, data):
        if not data or data['current_price'] == 0:
            return None
        pe_score = max(0, min(100, 100 - (data['pe_ratio'] or 0)))
        pb_score = max(0, min(100, 100 - (data['pb_ratio'] or 0)))
        div_score = min(100, (data['dividend_yield'] or 0) * 1000)
        valuation_score = (pe_score * 0.5 + pb_score * 0.3 + div_score * 0.2)
        position_in_range = ((data['current_price'] - data['price_52w_low']) / (data['price_52w_high'] - data['price_52w_low'])) * 100 if data['price_52w_high'] != data['price_52w_low'] else 50
        price_change_3m = ((data['current_price'] - data['price_3m_ago']) / data['price_3m_ago'] * 100) if data['price_3m_ago'] != 0 else 0
        momentum_trend = min(100, max(0, price_change_3m * 2 + 50))
        momentum_score = (position_in_range * 0.6 + momentum_trend * 0.4)
        sentiment_score = 50
        composite = (valuation_score * 0.4) + (momentum_score * 0.35) + (sentiment_score * 0.25)
        return {
            'ticker': data['ticker'],
            'composite_score': round(composite, 2),
            'valuation_score': round(valuation_score, 2),
            'momentum_score': round(momentum_score, 2),
            'sentiment_score': round(sentiment_score, 2),
            'current_price': round(data['current_price'], 2),
            'pe_ratio': round(data['pe_ratio'], 2) if data['pe_ratio'] else 0
        }
    
    def run_weekly_analysis(self):
        print("\n🔍 Starting stock analysis...")
        ftse_results = []
        sp500_results = []
        print("📊 Analyzing FTSE 100 stocks...")
        for ticker in self.ftse_100_stocks:
            print(f"  • {ticker}", end=" ")
            data = self.get_stock_data(ticker)
            if data:
                score = self.score_stock(data)
                if score:
                    ftse_results.append(score)
                    print(f"✓ ({score['composite_score']})")
                else:
                    print("✗")
            else:
                print("✗")
        print("\n📊 Analyzing S&P 500 stocks...")
        for ticker in self.sp_500_stocks:
            print(f"  • {ticker}", end=" ")
            data = self.get_stock_data(ticker)
            if data:
                score = self.score_stock(data)
                if score:
                    sp500_results.append(score)
                    print(f"✓ ({score['composite_score']})")
                else:
                    print("✗")
            else:
                print("✗")
        results = {
            'ftse_100': {'stocks': ftse_results, 'timestamp': datetime.now().isoformat()},
            's_and_p_500': {'stocks': sp500_results, 'timestamp': datetime.now().isoformat()}
        }
        with open('stock_picks.json', 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n✅ Analysis complete! Saved {len(ftse_results) + len(sp500_results)} stocks")
        if self.email_config:
            self.send_email_report(results)
    
    def send_email_report(self, results):
        try:
            ftse_top = sorted(results['ftse_100']['stocks'], key=lambda x: x['composite_score'], reverse=True)[:5]
            sp500_top = sorted(results['s_and_p_500']['stocks'], key=lambda x: x['composite_score'], reverse=True)[:5]
            html = f"<html><body><h1>AI Stock Picker Report</h1><p>{datetime.now()}</p></body></html>"
            msg = MIMEMultipart('alternative')
            msg['Subject'] = 'Stock Picker Report'
            msg['From'] = self.email_config['sender_email']
            msg['To'] = self.email_config['recipient_email']
            msg.attach(MIMEText(html, 'html'))
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
                server.login(self.email_config['sender_email'], self.email_config['sender_password'])
                server.send_message(msg)
            print("✅ Email sent!")
        except Exception as e:
            print(f"❌ Email error: {e}")
    
    def start_scheduler(self):
        self.scheduler.add_job(self.run_weekly_analysis, 'cron', day_of_week='mon', hour=9, minute=0)
        self.scheduler.start()
        print("📅 Scheduler started - Monday 9 AM")
    
    def stop_scheduler(self):
        if self.scheduler.running:
            self.scheduler.shutdown()

if __name__ == '__main__':
    config = None
    try:
        with open('config.json') as f:
            config = json.load(f)
    except:
        pass
    picker = StockPicker(email_config=config)
    print("\n" + "="*60)
    print("🤖 AI STOCK PICKER")
    print("="*60)
    print("\n1️⃣  Run analysis now")
    print("2️⃣  Start weekly scheduler")
    print("3️⃣  View saved results")
    print("4️⃣  Exit")
    choice = input("\nSelect option (1-4): ").strip()
    if choice == '1':
        picker.run_weekly_analysis()
    elif choice == '2':
        picker.start_scheduler()
        import time
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            picker.stop_scheduler()
    elif choice == '3':
        try:
            with open('stock_picks.json') as f:
                data = json.load(f)
            print("\n✅ Saved results:")
            print(json.dumps(data, indent=2))
        except:
            print("❌ No saved results found")
    else:
        print("Goodbye!")
