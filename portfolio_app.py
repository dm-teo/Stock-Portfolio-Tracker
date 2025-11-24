from flask import Flask, render_template, request, redirect, url_for, session
import users_db as db
from werkzeug.security import check_password_hash
from alpha_vantage.timeseries import TimeSeries
import pandas as pd

app = Flask(__name__)

app.secret_key = 'Asdfr_225618'

@app.route('/')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    # If they are logged in, show them the dashboard.

    user_id = session['user_id']
    # Fetch the user's portfolio from the database
    portfolio_date = db.get_user_portfolio(user_id)

    enriched_portfolio = []
    total_portfolio_value = 0
    total_invested = 0

    chart_labels = []
    chart_data = []

    api_key = 'IZLJ1PQL1WKF6458'
    ts = TimeSeries(key=api_key, output_format='pandas')

    #loop through each stock the user owns
    for stock in portfolio_date:
        ticker = stock[0]
        shares = stock[1]
        purchase_price = stock[2]

        try:
            #for each stock call the api to get the latwst price
            data, meta = ts.get_intraday(symbol=ticker, interval="1min", outputsize='compact')
            current_price = data['4. close'].iloc[0]  #get the most recent closing price

        except Exception as e:
            print(f"Could not retrieve price for {ticker}: {e}")
            current_price = None  # If API fails, we'll handle it gracefully

        current_value = shares * current_price if current_price is not None else 0

        chart_labels.append(ticker)
        chart_data.append(current_value)

        investment_cost = shares * purchase_price
        profit_loss = current_value - investment_cost

        # 5. Build a new, richer data structure (a dictionary)
        enriched_stock = {
            'ticker': ticker,
            'shares': shares,
            'purchase_price': purchase_price,
            'current_price': current_price,
            'current_value': current_value,
            'profit_loss': profit_loss
        }
        enriched_portfolio.append(enriched_stock)

        total_portfolio_value += current_value
        total_invested += investment_cost

    total_profit_loss = total_portfolio_value - total_invested

    return render_template('portfolio_dashboard.html',
                           portfolio=enriched_portfolio,
                           total_value=total_portfolio_value,
                           total_profit=total_profit_loss,
                           chart_data=chart_data,
                           chart_labels=chart_labels)




@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        # This code runs ONLY when the user submits the login form.
        # We get the username/password from the hidden request body.
        username = request.form['username']
        password = request.form['password']
        if db.add_user(username, password):
            # If user was added successfully, send them to the login page.
            return redirect(url_for('login'))
    else:
        # This implicitly means if request.method == 'GET'
        # This code runs when the user first visits the /login page.
        # We are just GETTING the blank login page to show them.
        return render_template('register.html')


@app.route('/login', methods = ['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = db.get_user(username)
        if user and check_password_hash(user[2], password):
            #user[2] is the hashed password from the database.
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect(url_for('dashboard'))

        else:
            return render_template('login.html', error = "Invalid credentials")

    else:
        return render_template('login.html')

@app.route('/logout')
def logout():
    return render_template('login.html')

@app.route('/add_stock', methods=['POST'])
def add_stock():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    else:
        ticker = request.form['ticker'].upper()
        shares = float(request.form['shares'])
        price = float(request.form['price'])

        # Use the session to get the logged-in user's ID
        user_id = session['user_id']

        # Call the database function to add the stock
        db.add_stock_to_portfolio(user_id, ticker, shares, price)

        return redirect(url_for('dashboard'))

if __name__ == "__main__":
    db.init_users_db()
    app.run(debug=True)
