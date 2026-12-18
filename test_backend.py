
import requests

BASE_URL = "http://127.0.0.1:5000"

passed = 0
failed = 0


def test_api(name, method, endpoint, data=None):
    global passed, failed

    try:
        url = BASE_URL + endpoint

        if method == "GET":
            response = requests.get(url, timeout=10)

        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)

        elif method == "PUT":
            response = requests.put(url, json=data, timeout=10)

        elif method == "DELETE":
            response = requests.delete(url, timeout=10)

        if response.status_code < 400:
            print(f"[PASS] {name} - {response.status_code}")
            passed += 1

        else:
            print(f"[FAIL] {name} - {response.status_code}")
            print(response.text)
            failed += 1

    except Exception as error:
        print(f"[FAIL] {name} - {error}")
        failed += 1


print("\n================================")
print("     SPENDWISE AI BACKEND TEST")
print("================================\n")


# Basic application
test_api("Home", "GET", "/")
test_api("Health", "GET", "/health")
test_api("API Overview", "GET", "/api")


# Transactions
test_api("All Transactions", "GET", "/api/transactions")
test_api("Today's Spending", "GET", "/api/transactions/today")
test_api("Monthly Spending", "GET", "/api/transactions/monthly")
test_api("Category Spending", "GET", "/api/transactions/categories")


# Budgets
test_api("All Budgets", "GET", "/api/budgets")
test_api("Budget Status", "GET", "/api/budgets/1/status")


# Savings
test_api("Savings Goals", "GET", "/api/savings")


# Analytics
test_api("Financial Analytics", "GET", "/api/analytics/summary")
test_api("Monthly Analytics", "GET", "/api/analytics/monthly")
test_api("Category Analytics", "GET", "/api/analytics/categories")
test_api("Daily Analytics", "GET", "/api/analytics/daily")
test_api("Average Daily Spending", "GET", "/api/analytics/average-daily")


# Reports
test_api("Financial Report", "GET", "/api/reports/financial")
test_api("Monthly Report", "GET", "/api/reports/monthly")
test_api("Category Report", "GET", "/api/reports/categories")
test_api("Spending Report", "GET", "/api/reports/spending")


# Profile
test_api("User Profile", "GET", "/api/profile")


# Alerts
test_api("Alerts", "GET", "/api/alerts")


# AI Assistant
test_api(
    "Chatbot Today's Spending",
    "POST",
    "/api/assistant/chat",
    {"message": "How much did I spend today?"}
)

test_api(
    "Chatbot Monthly Spending",
    "POST",
    "/api/assistant/chat",
    {"message": "How much did I spend this month?"}
)

test_api(
    "Chatbot Food Spending",
    "POST",
    "/api/assistant/chat",
    {"message": "How much did I spend on food?"}
)

test_api(
    "Chatbot Budget",
    "POST",
    "/api/assistant/chat",
    {"message": "Show my budget"}
)

test_api(
    "Chatbot Savings",
    "POST",
    "/api/assistant/chat",
    {"message": "Show my savings"}
)

test_api(
    "Chatbot Financial Summary",
    "POST",
    "/api/assistant/chat",
    {"message": "Show my financial summary"}
)

test_api(
    "Chatbot Help",
    "POST",
    "/api/assistant/chat",
    {"message": "help"}
)


print("\n================================")
print("          TEST RESULTS")
print("================================")
print(f"Passed : {passed}")
print(f"Failed : {failed}")
print(f"Total  : {passed + failed}")

if failed == 0:
    print("\nALL TESTS PASSED SUCCESSFULLY!")
else:
    print("\nSOME TESTS FAILED. CHECK THE ERRORS ABOVE.")
