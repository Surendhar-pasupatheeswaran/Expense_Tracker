from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Expense, Income
from django.db import models
from django.db.models import Sum, Avg
from django.utils import timezone
from datetime import timedelta
import json
from django.db.models import Sum, Avg
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Expense, Income
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = UserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')



@login_required
def dashboard(request):
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # --- Handle POST requests ---
    if request.method == 'POST':
        if 'add_income' in request.POST:
            amount = request.POST.get('income_amount')
            if amount:
                Income.objects.create(user=request.user, amount=amount)
                messages.success(request, 'Income added successfully!')
                return redirect('dashboard')

        elif 'add_expense' in request.POST:
            amount = request.POST.get('expense_amount')
            category = request.POST.get('category')
            if amount and category:
                Expense.objects.create(user=request.user, amount=amount, category=category)
                messages.success(request, 'Expense added successfully!')
                return redirect('dashboard')

    # --- Current month data ---
    expenses_qs = Expense.objects.filter(user=request.user, created_at__gte=month_start)
    incomes_qs = Income.objects.filter(user=request.user, created_at__gte=month_start)

    total_expense = expenses_qs.aggregate(total=Sum('amount'))['total'] or 0
    total_income = incomes_qs.aggregate(total=Sum('amount'))['total'] or 0
    net_balance = total_income - total_expense

    avg_income = Income.objects.filter(user=request.user).aggregate(Avg('amount'))['amount__avg'] or 0
    avg_expense = Expense.objects.filter(user=request.user).aggregate(Avg('amount'))['amount__avg'] or 0

    category_data = expenses_qs.values('category').annotate(total=Sum('amount')).order_by('-total')
    highest_category = category_data[0]['category'] if category_data else 'N/A'

    # --- Chart Data (last 6 months) ---
    six_months_ago = now - timedelta(days=180)
    expense_trends_qs = (
        Expense.objects.filter(user=request.user, created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )
    income_trends_qs = (
        Income.objects.filter(user=request.user, created_at__gte=six_months_ago)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Sum('amount'))
        .order_by('month')
    )
    pie_data_qs = expenses_qs.values('category').annotate(total=Sum('amount'))

    # Serialize data to JSON for Chart.js
    expense_trends = json.dumps(list(expense_trends_qs), default=str)
    income_trends = json.dumps(list(income_trends_qs), default=str)
    pie_data = json.dumps(list(pie_data_qs), default=str)

    # --- Last transactions ---
    last_expenses = Expense.objects.filter(user=request.user).order_by('-created_at')[:10]
    last_incomes = Income.objects.filter(user=request.user).order_by('-created_at')[:10]
    transactions = sorted(list(last_expenses) + list(last_incomes), key=lambda x: x.created_at, reverse=True)[:10]

    # Budget alert
    budget_alert = None
    if total_income > 0 and total_expense > 0 and total_expense > 0.8 * total_income:
        budget_alert = "Warning: You have spent over 80% of your income this month!"

    context = {
        'average_expense': round(avg_expense, 2),
        'average_income': round(avg_income, 2),
        'net_balance': net_balance,
        'highest_category': highest_category,
        'expense_trends': expense_trends,  # JSON
        'income_trends': income_trends,    # JSON
        'pie_data': pie_data,              # JSON
        'transactions': transactions,
        'budget_alert': budget_alert,
    }

    return render(request, 'accounts/dashboard.html', context)


from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from django.http import HttpResponse

@login_required
def download_report(request):
    # Fetch data for the user
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    expenses_qs = Expense.objects.filter(user=request.user, created_at__gte=month_start)
    incomes_qs = Income.objects.filter(user=request.user, created_at__gte=month_start)

    total_expense = expenses_qs.aggregate(total=Sum('amount'))['total'] or 0
    total_income = incomes_qs.aggregate(total=Sum('amount'))['total'] or 0
    net_balance = total_income - total_expense

    avg_income = Income.objects.filter(user=request.user).aggregate(Avg('amount'))['amount__avg'] or 0
    avg_expense = Expense.objects.filter(user=request.user).aggregate(Avg('amount'))['amount__avg'] or 0

    category_data = expenses_qs.values('category').annotate(total=Sum('amount')).order_by('-total')
    highest_category = category_data[0]['category'] if category_data else 'N/A'

    # Generate PDF response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Expense_Report_{now.strftime("%Y_%m_%d")}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(f"<b>Expense Report for {request.user.username}</b>", styles['Title']))
    elements.append(Spacer(1, 12))

    # Summary Table
    data = [
        ['Total Income', f"{total_income:.2f}"],
        ['Total Expense', f"{total_expense:.2f}"],
        ['Net Balance', f"{net_balance:.2f}"],
        ['Average Income', f"{avg_income:.2f}"],
        ['Average Expense', f"{avg_expense:.2f}"],
        ['Highest Spending Category', highest_category],
    ]
    table = Table(data, colWidths=[200, 200])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 12))

    # Financial Advice
    advice = []
    if total_income > 0:
        expense_ratio = (total_expense / total_income) * 100
        if expense_ratio > 80:
            advice.append("⚠️ You have spent over 80% of your income. Reduce unnecessary expenses.")
        elif expense_ratio > 50:
            advice.append("💡 You have spent more than half your income. Save at least 20% each month.")
        else:
            advice.append("✅ Good job! You are spending wisely.")
    else:
        advice.append("❗ No income recorded this month. Please track your earnings.")

    advice.append("📌 Tip: Use the 50/30/20 rule — 50% needs, 30% wants, 20% savings.")
    advice.append("📌 Track your expenses weekly to avoid overspending.")
    advice.append("📌 Build an emergency fund of at least 3–6 months of expenses.")

    elements.append(Paragraph("<b>Financial Advice:</b>", styles['Heading2']))
    for tip in advice:
        elements.append(Paragraph(tip, styles['Normal']))
        elements.append(Spacer(1, 6))

    doc.build(elements)
    return response



def logout_view(request):
    logout(request)
    return redirect('login')