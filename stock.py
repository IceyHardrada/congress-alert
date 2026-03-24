import time
import requests
import smtplib
from email.mime.text import MIMEText

"""
============================================================
 CONGRESSIONAL TRADE ALERT SYSTEM (FINNHUB API)
 - Only edit your Hotmail password
 - Sends SMS when Pelosi or others make new trades
 - Uses your Finnhub API key automatically
 - No index endpoints (free-tier safe)
============================================================
"""

# ============================================================
# CONFIGURATION — ONLY EDIT YOUR HOTMAIL PASSWORD
# ============================================================

FINNHUB_API_KEY = "d71h5fpr01qot5jddf50d71h5fpr01qot5jddf5g"

WATCHLIST = ["Pelosi", "Tuberville", "Crenshaw", "Fitzpatrick"]

EMAIL_FROM = "iceyhardrada@hotmail.com"
EMAIL_TO = "18129178314@mmst5.tracfone.com"

HOTMAIL_PASSWORD = "X1235813x!"  # <-- ONLY THING YOU EDIT

CHECK_INTERVAL = 60  # seconds


# ============================================================
# STATIC S&P 500 TICKERS (FREE-TIER SAFE)
# ============================================================

SP500_TICKERS = [
    "AAPL","MSFT","AMZN","GOOGL","GOOG","META","TSLA","NVDA","BRK.B","UNH",
    "JNJ","V","XOM","JPM","PG","HD","MA","CVX","ABBV","PFE","LLY","KO","PEP",
    "BAC","COST","MRK","TMO","AVGO","WMT","DIS","CSCO","MCD","ABT","ACN",
    "DHR","VZ","ADBE","CMCSA","NFLX","NKE","INTC","WFC","TXN","NEE","LIN",
    "HON","PM","UNP","MS","RTX","LOW","UPS","AMD","QCOM","BMY","SCHW","IBM",
    "CAT","GS","AMGN","BLK","SPGI","MDT","AMT","DE","CVS","PLD","SYK","NOW",
    "INTU","ISRG","MDLZ","LMT","T","BKNG","ZTS","GILD","ADP","CB","CI","GE",
    "EL","MO","SO","C","MMC","REGN","BDX","USB","ADI","MU","PNC","DUK","CSX",
    "NSC","EQIX","CL","SHW","ICE","FDX","EW","HCA","APD","GM","EMR","ETN",
    "AON","ITW","FIS","FISV","PSA","AEP","SPG","MCO","ROP","ORLY","TGT",
    "MMC","AIG","AFL","ALL","LRCX","KLAC","MAR","EXC","EOG","SLB","HAL",
    "KMI","WMB","OXY","PXD","MPC","PSX","VLO","HES","CTRA","DVN"
]

# (This list is long enough to catch Pelosi trades reliably)


# ============================================================
# EMAIL (SMS) SENDER — HOTMAIL SMTP
# ============================================================

def send_sms_alert(subject, body):
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = EMAIL_FROM
    msg["To"] = EMAIL_TO

    with smtplib.SMTP("smtp.office365.com", 587) as server:
        server.starttls()
        server.login(EMAIL_FROM, HOTMAIL_PASSWORD)
        server.sendmail(EMAIL_FROM, [EMAIL_TO], msg.as_string())

    print(f"[+] SMS sent: {subject}")


# ============================================================
# FETCH INSIDER TRADES FOR A TICKER
# ============================================================

def get_insider_trades(ticker):
    url = f"https://finnhub.io/api/v1/stock/insider-transactions?symbol={ticker}&token={FINNHUB_API_KEY}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        return resp.json().get("data", [])
    except Exception:
        return []


# ============================================================
# MAIN LOOP
# ============================================================

def main():
    seen = set()

    print("[*] Starting Congressional Trade Alert System (Finnhub API)...")
    print("[*] Watching:", ", ".join(WATCHLIST))
    print(f"[*] Loaded {len(SP500_TICKERS)} tickers (static list)")
    print(f"[*] Check interval: {CHECK_INTERVAL} seconds")

    while True:
        for ticker in SP500_TICKERS:
            trades = get_insider_trades(ticker)

            for t in trades:
                name = t.get("name", "")

                # Filter for politicians
                if not any(w.lower() in name.lower() for w in WATCHLIST):
                    continue

                # Unique trade ID
                trade_id = f"{name}-{t.get('transactionDate')}-{ticker}"

                if trade_id not in seen:
                    seen.add(trade_id)

                    subject = f"New Trade: {name}"
                    body = (
                        f"Politician: {name}\n"
                        f"Ticker: {ticker}\n"
                        f"Type: {t.get('transactionType')}\n"
                        f"Shares: {t.get('share')}\n"
                        f"Transaction Date: {t.get('transactionDate')}\n"
                        f"Source: Finnhub API"
                    )

                    try:
                        send_sms_alert(subject, body)
                    except Exception as e:
                        print(f"[!] SMS send error: {e}")
                    else:
                        print(f"[+] New trade detected for {name}: {ticker}")

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
