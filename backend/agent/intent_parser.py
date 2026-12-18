
import re


def parse_intent(message):
    text = message.lower().strip()

    # Add expense
    if any(word in text for word in ["add expense", "spent", "paid", "expense of", "log expense"]):
        if any(word in text for word in ["how much", "total", "show", "spent today", "spent this month"]):
            pass
        else:
            amount_match = re.search(r"(?:₹|rs\.?|rupees?)?\s*(\d+(?:\.\d+)?)", text)

            if amount_match:
                amount = float(amount_match.group(1))

                category = "Other"
                categories = [
                    "food", "travel", "shopping", "education",
                    "health", "entertainment", "bills", "fuel"
                ]

                for item in categories:
                    if item in text:
                        category = item.title()
                        break

                description = text
                return {
                    "intent": "add_expense",
                    "amount": amount,
                    "category": category,
                    "description": description
                }

    # Add income
    if any(word in text for word in ["add income", "received salary", "income of", "earned"]):
        amount_match = re.search(r"(?:₹|rs\.?|rupees?)?\s*(\d+(?:\.\d+)?)", text)

        if amount_match:
            return {
                "intent": "add_income",
                "amount": float(amount_match.group(1)),
                "category": "Income",
                "description": text
            }

    # Today's spending
    if "today" in text and any(word in text for word in ["spent", "expense", "spending", "much"]):
        return {"intent": "today_spending"}

    # Yesterday spending
    if "yesterday" in text and any(word in text for word in ["spent", "expense", "spending", "much"]):
        return {"intent": "yesterday_spending"}

    # Monthly spending
    if any(word in text for word in ["this month", "monthly spending", "month spending"]):
        return {"intent": "monthly_spending"}

    # Category spending
    if any(word in text for word in ["food", "travel", "shopping", "fuel", "education", "health"]):
        if any(word in text for word in ["spent", "spending", "expense", "much"]):
            return {
                "intent": "category_spending",
                "category": next(
                    word.title() for word in
                    ["food", "travel", "shopping", "fuel", "education", "health"]
                    if word in text
                )
            }

    # Budget
    if "budget" in text:
        return {"intent": "budget_status"}

    # Savings
    if "saving" in text or "savings" in text:
        return {"intent": "savings_status"}

    # Financial summary
    if any(word in text for word in ["balance", "financial summary", "total income", "total expense"]):
        return {"intent": "financial_summary"}

    # Help
    if any(word in text for word in ["help", "what can you do", "commands"]):
        return {"intent": "help"}

    return {"intent": "unknown"}
