import yfinance as yf
import pandas as pd
from django.shortcuts import render, redirect
from .models import Investment
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages


@login_required
def dashboard(request):
    if request.method == 'POST':
        ticker = request.POST.get('ticker', '').strip().upper()

        try:
            # Force conversion to float to prevent "side-by-side" string errors
            new_qty = float(request.POST.get('quantity', 0))
            new_price = float(request.POST.get('price', 0))
        except (ValueError, TypeError):
            messages.error(request, "Please enter valid numbers.")
            return redirect('dashboard')

        if ticker and new_qty > 0:
            # This handles the "Appending" logic
            investment, created = Investment.objects.get_or_create(
                user=request.user,
                ticker=ticker,
                defaults={'quantity': 0, 'purchase_price': 0}
            )

            current_qty = float(investment.quantity)
            current_price = float(investment.purchase_price)

            total_qty = current_qty + new_qty

            if total_qty > 0:
                # Weighted Average Price calculation
                avg_price = ((current_qty * current_price) +
                             (new_qty * new_price)) / total_qty

                investment.quantity = total_qty
                investment.purchase_price = avg_price
                investment.save()

                messages.success(request, f"Successfully updated {ticker}.")
            return redirect('dashboard')

    # Display Logic
    holdings = Investment.objects.filter(user=request.user)

    if not holdings.exists():
        return render(request, 'portfolio/dashboard.html', {
            'portfolio': [], 'grand_total': "$0.00", 'net_profit_loss': "$0.00"
        })

    symbols = list(set(h.ticker for h in holdings))

    try:
        df = yf.download(symbols, period="1d", interval="1m")['Close']
        prices = df.iloc[-1]
    except Exception:
        return render(request, 'portfolio/dashboard.html', {'error_message': "Market data unavailable."})

    rows = []
    total_val = 0
    total_cost = 0

    for item in holdings:
        try:
            # Handle yfinance single vs multiple ticker data format
            if len(symbols) > 1:
                curr_price = float(prices[item.ticker.upper()])
            else:
                curr_price = float(prices)

            mkt_val = float(item.quantity) * curr_price
            cost = float(item.quantity) * float(item.purchase_price)
            diff = mkt_val - cost

            total_val += mkt_val
            total_cost += cost

            rows.append({
                'symbol': item.ticker.upper(),
                'shares': item.quantity,
                'mkt_val': f"${mkt_val:,.2f}",
                'profit_loss': f"${diff:,.2f}",
                'is_up': diff >= 0
            })
        except (KeyError, TypeError):
            continue

    net_p_l = total_val - total_cost

    return render(request, 'portfolio/dashboard.html', {
        'portfolio': rows,
        'grand_total': f"${total_val:,.2f}",
        'net_profit_loss': f"${net_p_l:,.2f}",
        'is_up': net_p_l >= 0
    })


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created! Log in below.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'portfolio/register.html', {'form': form})
