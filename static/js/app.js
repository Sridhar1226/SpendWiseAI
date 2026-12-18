
"use strict";

/* =========================================================
   SPENDWISE AI - COMPLETE APP.JS
   ========================================================= */

const API = "/api";

let spendingChart = null;
let categoryChart = null;
let currentPage = "dashboard";
let transactionType = "expense";

const originalDashboardHTML = document.getElementById("content").innerHTML;

/* ================= HELPERS ================= */

const $ = id => document.getElementById(id);

function money(value) {
    return "₹" + Number(value || 0).toLocaleString("en-IN", {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

function num(value) {
    const n = Number(value);
    return Number.isFinite(n) ? n : 0;
}

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, c => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[c]));
}

async function api(url, options = {}) {
    const response = await fetch(API + url, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        }
    });

    const data = await response.json();

    if (!response.ok || data.success === false) {
        throw new Error(data.message || data.error || "Request failed");
    }

    return data;
}

function toast(message) {
    const element = $("toast");

    if (!element) {
        alert(message);
        return;
    }

    element.textContent = message;
    element.classList.add("show");

    setTimeout(() => element.classList.remove("show"), 3000);
}

function todayDate() {
    const d = new Date();

    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function destroyCharts() {
    if (spendingChart) {
        spendingChart.destroy();
        spendingChart = null;
    }

    if (categoryChart) {
        categoryChart.destroy();
        categoryChart = null;
    }
}

/* ================= NAVIGATION ================= */

document.querySelectorAll("[data-page]").forEach(button => {
    button.addEventListener("click", () => {
        showPage(button.dataset.page);
    });
});

async function showPage(page) {
    currentPage = page;

    document.querySelectorAll(".nav").forEach(button => {
        button.classList.toggle("active", button.dataset.page === page);
    });

    if ($("pageTitle")) {
        $("pageTitle").textContent =
            page.charAt(0).toUpperCase() + page.slice(1);
    }

    destroyCharts();

    if (page === "dashboard") {
        $("content").innerHTML = originalDashboardHTML;
        await loadDashboard();
        return;
    }

    try {
        switch (page) {
            case "transactions":
                await renderTransactions();
                break;

            case "budgets":
                await renderBudgets();
                break;

            case "savings":
                await renderSavings();
                break;

            case "analytics":
                await renderAnalytics();
                break;

            case "assistant":
                renderAssistant();
                break;

            case "reports":
                await renderReports();
                break;

            case "profile":
                await renderProfile();
                break;

            case "alerts":
                await renderAlerts();
                break;

            default:
                $("content").innerHTML = "<div class='card'>Page not found.</div>";
        }
    } catch (error) {
        $("content").innerHTML = `
            <div class="card">
                <h2>Error</h2>
                <p>${escapeHTML(error.message)}</p>
                <button onclick="showPage('dashboard')">Dashboard</button>
            </div>`;
    }
}

/* ================= DASHBOARD ================= */

async function loadDashboard() {
    destroyCharts();

    try {
        const [
            summaryRes,
            txRes,
            budgetRes,
            savingsRes,
            categoryRes
        ] = await Promise.all([
            api("/analytics/summary"),
            api("/transactions"),
            api("/budgets"),
            api("/savings"),
            api("/analytics/categories")
        ]);

        const summary = summaryRes.data || summaryRes;
        const transactions = txRes.transactions || [];
        const budgets = budgetRes.budgets || [];
        const goals = savingsRes.goals || [];

        /* Financial cards */

        if ($("balance"))
            $("balance").textContent = money(summary.net_balance);

        if ($("expenses"))
            $("expenses").textContent = money(summary.total_expenses);

        if ($("income"))
            $("income").textContent = money(summary.total_income);

        /* Savings */

        const totalTarget = goals.reduce(
            (sum, goal) => sum + num(goal.target_amount), 0
        );

        const totalSaved = goals.reduce(
            (sum, goal) => sum + num(goal.current_amount), 0
        );

        const savingsPercentage = totalTarget > 0
            ? Math.min(100, totalSaved / totalTarget * 100)
            : 0;

        if ($("savingsPercent"))
            $("savingsPercent").textContent =
                savingsPercentage.toFixed(1) + "%";

        if ($("savingsBar"))
            $("savingsBar").style.width = savingsPercentage + "%";

        if ($("savingsText"))
            $("savingsText").textContent =
                money(totalSaved) + " saved across your goals";

        /* Recent transactions */

        if ($("recentList")) {
            $("recentList").innerHTML = transactions.slice(0, 5).map(tx => `
                <div class="recent-item">
                    <div>
                        <strong>${escapeHTML(tx.description)}</strong>
                        <small>${escapeHTML(tx.category)} • ${escapeHTML(tx.transaction_date)}</small>
                    </div>

                    <strong style="color:${tx.transaction_type === "income" ? "#00d68f" : "#ff4fa3"}">
                        ${tx.transaction_type === "income" ? "+" : "−"}${money(tx.amount)}
                    </strong>
                </div>
            `).join("") || "<p>No transactions.</p>";
        }

        /* Budget preview */

        if ($("budgetPreview")) {
            $("budgetPreview").innerHTML = budgets.slice(0, 3).map(b => `
                <div class="budget-preview-item">
                    <strong>${escapeHTML(b.category)}</strong>
                    <p>Budget: ${money(b.amount)}</p>
                    <small>${escapeHTML(b.start_date)} → ${escapeHTML(b.end_date)}</small>
                </div>
            `).join("") || "<p>No budgets.</p>";
        }

        /* Savings preview */

        if ($("goalPreview")) {
            $("goalPreview").innerHTML = goals.slice(0, 3).map(g => `
                <div class="goal-preview-item">
                    <strong>${escapeHTML(g.name)}</strong>
                    <p>${money(g.current_amount)} / ${money(g.target_amount)}</p>

                    <div class="progress">
                        <div style="width:${Math.min(100, num(g.progress_percentage))}%"></div>
                    </div>

                    <small>${num(g.progress_percentage).toFixed(1)}%</small>
                </div>
            `).join("") || "<p>No savings goals.</p>";
        }

        /* Correct charts */

        createSpendingChart(transactions);
        createCategoryChart(categoryRes);

    } catch (error) {
        console.error("Dashboard error:", error);
        toast("Dashboard error: " + error.message);
    }
}

/* ================= SPENDING CHART ================= */

function createSpendingChart(transactions) {
    const canvas = $("spendingChart");

    if (!canvas || typeof Chart === "undefined") {
        console.error("Chart.js not loaded");
        return;
    }

    if (spendingChart) spendingChart.destroy();

    const days = Number($("chartRange")?.value || 7);

    const labels = [];
    const dates = [];
    const expenseTotals = {};
    const incomeTotals = {};

    for (let i = days - 1; i >= 0; i--) {
        const d = new Date();
        d.setDate(d.getDate() - i);

        const key = [
            d.getFullYear(),
            String(d.getMonth() + 1).padStart(2, "0"),
            String(d.getDate()).padStart(2, "0")
        ].join("-");

        dates.push(key);

        labels.push(d.toLocaleDateString("en-IN", {
            day: "numeric",
            month: "short"
        }));

        expenseTotals[key] = 0;
        incomeTotals[key] = 0;
    }

    transactions.forEach(tx => {
        const date = tx.transaction_date;
        const amount = num(tx.amount);

        if (!(date in expenseTotals)) return;

        if (tx.transaction_type === "expense") {
            expenseTotals[date] += amount;
        } else if (tx.transaction_type === "income") {
            incomeTotals[date] += amount;
        }
    });

    spendingChart = new Chart(canvas, {
        type: "line",

        data: {
            labels,

            datasets: [
                {
                    label: "Expenses",
                    data: dates.map(date => expenseTotals[date]),
                    borderColor: "#ff4fa3",
                    backgroundColor: "rgba(255,79,163,.15)",
                    fill: true,
                    tension: 0.3
                },

                {
                    label: "Income",
                    data: dates.map(date => incomeTotals[date]),
                    borderColor: "#00d68f",
                    backgroundColor: "rgba(0,214,143,.1)",
                    fill: false,
                    tension: 0.3
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            scales: {
                y: {
                    beginAtZero: true,

                    ticks: {
                        callback: value => "₹" +
                            Number(value).toLocaleString("en-IN")
                    }
                }
            }
        }
    });
}

/* ================= CATEGORY CHART ================= */

function createCategoryChart(response) {
    const canvas = $("categoryChart");

    if (!canvas || typeof Chart === "undefined") return;

    if (categoryChart) categoryChart.destroy();

    const categoryData =
        response?.data?.category_spending || {};

    const labels = Object.keys(categoryData);
    const values = Object.values(categoryData).map(value => num(value));

    categoryChart = new Chart(canvas, {
        type: "doughnut",

        data: {
            labels,

            datasets: [{
                data: values,

                backgroundColor: [
                    "#7957ff",
                    "#00b8ff",
                    "#ff4fa3",
                    "#00d68f",
                    "#ffae42",
                    "#ff6464",
                    "#a855f7",
                    "#14b8a6"
                ],

                borderWidth: 0
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    position: "bottom"
                },

                tooltip: {
                    callbacks: {
                        label: context =>
                            context.label + ": " + money(context.parsed)
                    }
                }
            }
        }
    });
}

/* ================= CHART RANGE ================= */

document.addEventListener("change", async event => {
    if (event.target.id !== "chartRange") return;

    try {
        const result = await api("/transactions");
        createSpendingChart(result.transactions || []);
    } catch (error) {
        toast(error.message);
    }
});

/* ================= TRANSACTION MODAL ================= */

function openTransaction(type = "expense") {
    $("transactionModal").classList.add("active");

    setTransactionType(type);

    $("txDate").value = todayDate();
    $("txAmount").value = "";
    $("txDescription").value = "";
}

function setTransactionType(type) {
    transactionType = type;

    if ($("txType")) $("txType").value = type;

    document.querySelectorAll("[data-type]").forEach(button => {
        button.classList.toggle("selected", button.dataset.type === type);
    });

    if ($("txTitle")) {
        $("txTitle").textContent =
            type === "income" ? "Add Income" : "Add Expense";
    }
}

document.querySelectorAll("[data-type]").forEach(button => {
    button.addEventListener("click", () => {
        setTransactionType(button.dataset.type);
    });
});

$("transactionForm").addEventListener("submit", async event => {
    event.preventDefault();

    try {
        await api("/transactions", {
            method: "POST",

            body: JSON.stringify({
                transaction_type: transactionType,
                amount: num($("txAmount").value),
                category: $("txCategory").value,
                description: $("txDescription").value,
                transaction_date: $("txDate").value
            })
        });

        closeModal("transactionModal");
        toast("Transaction saved!");

        await showPage(currentPage);

    } catch (error) {
        toast(error.message);
    }
});

/* ================= BUDGET MODAL ================= */

function openBudget() {
    $("budgetModal").classList.add("active");

    const d = new Date();
    const last = new Date(d.getFullYear(), d.getMonth() + 1, 0);

    $("budgetStart").value = todayDate();

    $("budgetEnd").value =
        `${last.getFullYear()}-${String(last.getMonth() + 1).padStart(2, "0")}-${String(last.getDate()).padStart(2, "0")}`;
}

$("budgetForm").addEventListener("submit", async event => {
    event.preventDefault();

    try {
        await api("/budgets", {
            method: "POST",

            body: JSON.stringify({
                category: $("budgetCategory").value,
                amount: num($("budgetAmount").value),
                start_date: $("budgetStart").value,
                end_date: $("budgetEnd").value
            })
        });

        closeModal("budgetModal");
        toast("Budget saved!");

        await showPage(currentPage);

    } catch (error) {
        toast(error.message);
    }
});

/* ================= SAVINGS MODAL ================= */

function openGoal() {
    $("goalModal").classList.add("active");
}

$("goalForm").addEventListener("submit", async event => {
    event.preventDefault();

    try {
        await api("/savings", {
            method: "POST",

            body: JSON.stringify({
                name: $("goalName").value,
                target_amount: num($("goalTarget").value),
                target_date: $("goalDate").value || null
            })
        });

        closeModal("goalModal");
        toast("Goal created!");

        await showPage(currentPage);

    } catch (error) {
        toast(error.message);
    }
});

/* ================= MODALS ================= */

function closeModal(id) {
    $(id).classList.remove("active");
}

document.querySelectorAll("[data-close]").forEach(button => {
    button.addEventListener("click", () => {
        closeModal(button.dataset.close);
    });
});

/* ================= TRANSACTIONS PAGE ================= */

async function renderTransactions() {
    const result = await api("/transactions");
    const rows = result.transactions || [];

    $("content").innerHTML = `
        <section class="card">
            <h2>Transactions</h2>

            <button class="primary" onclick="openTransaction('expense')">+ Expense</button>
            <button class="primary" onclick="openTransaction('income')">+ Income</button>

            <div style="overflow-x:auto;margin-top:20px">
                <table style="width:100%">
                    <thead>
                        <tr>
                            <th>Date</th>
                            <th>Description</th>
                            <th>Category</th>
                            <th>Type</th>
                            <th>Amount</th>
                            <th>Action</th>
                        </tr>
                    </thead>

                    <tbody>
                        ${rows.map(tx => `
                            <tr>
                                <td>${escapeHTML(tx.transaction_date)}</td>
                                <td>${escapeHTML(tx.description)}</td>
                                <td>${escapeHTML(tx.category)}</td>
                                <td>${escapeHTML(tx.transaction_type)}</td>
                                <td>${money(tx.amount)}</td>
                                <td><button onclick="deleteTransaction(${tx.id})">Delete</button></td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>
        </section>`;
}

async function deleteTransaction(id) {
    if (!confirm("Delete transaction?")) return;

    try {
        await api("/transactions/" + id, { method: "DELETE" });

        toast("Transaction deleted!");

        await renderTransactions();

    } catch (error) {
        toast(error.message);
    }
}

/* ================= BUDGET PAGE ================= */

async function renderBudgets() {
    const result = await api("/budgets");
    const rows = result.budgets || [];

    $("content").innerHTML = `
        <section class="card">
            <h2>Budgets</h2>

            <button class="primary" onclick="openBudget()">+ Create Budget</button>

            ${rows.map(b => `
                <div class="budget-preview-item">
                    <h3>${escapeHTML(b.category)}</h3>
                    <p>Budget: ${money(b.amount)}</p>
                    <p>${escapeHTML(b.start_date)} → ${escapeHTML(b.end_date)}</p>
                    <button onclick="deleteBudget(${b.id})">Delete</button>
                </div>
            `).join("") || "<p>No budgets.</p>"}
        </section>`;
}

async function deleteBudget(id) {
    if (!confirm("Delete budget?")) return;

    try {
        await api("/budgets/" + id, { method: "DELETE" });

        toast("Budget deleted!");

        await renderBudgets();

    } catch (error) {
        toast(error.message);
    }
}

/* ================= SAVINGS PAGE ================= */

async function renderSavings() {
    const result = await api("/savings");
    const rows = result.goals || [];

    $("content").innerHTML = `
        <section class="card">
            <h2>Savings Goals</h2>

            <button class="primary" onclick="openGoal()">+ Create Goal</button>

            ${rows.map(g => `
                <div class="goal-preview-item">
                    <h3>${escapeHTML(g.name)}</h3>
                    <p>${money(g.current_amount)} / ${money(g.target_amount)}</p>
                    <p>${num(g.progress_percentage).toFixed(1)}% completed</p>

                    <button onclick="addSavings(${g.id})">Add Savings</button>
                    <button onclick="deleteGoal(${g.id})">Delete</button>
                </div>
            `).join("") || "<p>No goals.</p>"}
        </section>`;
}

async function addSavings(id) {
    const amount = prompt("Enter savings amount:");

    if (!amount || num(amount) <= 0) return;

    try {
        await api(`/savings/${id}/add`, {
            method: "POST",
            body: JSON.stringify({ amount: num(amount) })
        });

        toast("Savings updated!");

        await renderSavings();

    } catch (error) {
        toast(error.message);
    }
}

async function deleteGoal(id) {
    if (!confirm("Delete goal?")) return;

    try {
        await api("/savings/" + id, { method: "DELETE" });

        toast("Goal deleted!");

        await renderSavings();

    } catch (error) {
        toast(error.message);
    }
}

/* ================= ANALYTICS PAGE ================= */

async function renderAnalytics() {
    const result = await api("/analytics/summary");
    const s = result.data || result;

    $("content").innerHTML = `
        <section class="stats">
            <div class="stat green">
                <small>Net Balance</small>
                <h2>${money(s.net_balance)}</h2>
            </div>

            <div class="stat blue">
                <small>Total Expenses</small>
                <h2>${money(s.total_expenses)}</h2>
            </div>

            <div class="stat purple">
                <small>Total Income</small>
                <h2>${money(s.total_income)}</h2>
            </div>
        </section>`;
}

/* ================= REPORTS ================= */

async function renderReports() {
    const result = await api("/reports/financial");

    $("content").innerHTML = `
        <section class="card">
            <h2>Financial Report</h2>

            <pre style="white-space:pre-wrap;overflow-wrap:anywhere">${escapeHTML(JSON.stringify(result,null,2))}</pre>

            <button class="primary" onclick="downloadReport()">Download Report</button>
        </section>`;
}

async function downloadReport() {
    try {
        const result = await api("/reports/financial");

        const blob = new Blob([JSON.stringify(result, null, 2)], {
            type: "application/json"
        });

        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");

        a.href = url;
        a.download = "SpendWise_Report.json";
        a.click();

        URL.revokeObjectURL(url);

    } catch (error) {
        toast(error.message);
    }
}

/* ================= PROFILE ================= */

async function renderProfile() {
    const result = await api("/profile");
    const p = result.profile || result;

    $("content").innerHTML = `
        <section class="card" style="max-width:700px">
            <h2>Profile</h2>

            <form id="profileForm">
                <label>Name
                    <input id="profileName" value="${escapeHTML(p.name || "Sridhar")}" required>
                </label>

                <label>Currency
                    <select id="profileCurrency">
                        <option value="INR" ${p.currency === "INR" ? "selected" : ""}>INR</option>
                        <option value="USD" ${p.currency === "USD" ? "selected" : ""}>USD</option>
                        <option value="EUR" ${p.currency === "EUR" ? "selected" : ""}>EUR</option>
                    </select>
                </label>

                <label>Monthly Income
                    <input id="profileIncome" type="number" min="0" value="${num(p.monthly_income)}">
                </label>

                <button class="primary">Save Profile</button>
            </form>
        </section>`;

    $("profileForm").addEventListener("submit", async event => {
        event.preventDefault();

        try {
            await api("/profile", {
                method: "PUT",

                body: JSON.stringify({
                    name: $("profileName").value,
                    currency: $("profileCurrency").value,
                    monthly_income: num($("profileIncome").value)
                })
            });

            toast("Profile saved!");

        } catch (error) {
            toast(error.message);
        }
    });
}

/* ================= ALERTS ================= */

async function renderAlerts() {
    const result = await api("/alerts");
    const rows = result.alerts || [];

    $("content").innerHTML = `
        <section class="card">
            <h2>Alerts</h2>

            ${rows.map(a => `
                <div class="budget-preview-item">
                    <strong>${escapeHTML(a.alert_type)}</strong>
                    <p>${escapeHTML(a.message)}</p>
                    <small>${escapeHTML(a.created_at)}</small>

                    <button onclick="deleteAlert(${a.id})">Delete</button>
                </div>
            `).join("") || "<p>No alerts.</p>"}
        </section>`;
}

async function deleteAlert(id) {
    try {
        await api("/alerts/" + id, { method: "DELETE" });

        toast("Alert deleted!");

        await renderAlerts();

    } catch (error) {
        toast(error.message);
    }
}

/* ================= AI ASSISTANT ================= */

function renderAssistant() {
    $("content").innerHTML = `
        <section class="card assistant-page">
            <h2>🤖 SpendWise AI Assistant</h2>

            <p>Ask questions about your finances.</p>

            <div class="quick-questions">
                <button onclick="askAI('How much did I spend today?')">Today's Spending</button>
                <button onclick="askAI('How much did I spend this month?')">Monthly Spending</button>
                <button onclick="askAI('What are my total expenses?')">Total Expenses</button>
                <button onclick="askAI('What is my net balance?')">Net Balance</button>
                <button onclick="askAI('Show my category spending')">Category Spending</button>
                <button onclick="askAI('Show my budget status')">Budget Status</button>
                <button onclick="askAI('Show my savings progress')">Savings Progress</button>
                <button onclick="askAI('Give me spending advice')">Spending Advice</button>
            </div>

            <div id="chatMessages" class="chat-messages">
                <div class="chat-message bot">
                    Hello! I'm SpendWise AI. Ask me anything about your finances.
                </div>
            </div>

            <form id="chatForm" class="chat-input">
                <input id="chatInput" placeholder="Ask something..." required>
                <button class="primary">Send</button>
            </form>
        </section>`;

    $("chatForm").addEventListener("submit", event => {
        event.preventDefault();

        const question = $("chatInput").value.trim();

        if (question) askAI(question);
    });
}

async function askAI(question) {
    const messages = $("chatMessages");

    if (!messages) {
        await showPage("assistant");
        return;
    }

    const userMessage = document.createElement("div");
    userMessage.className = "chat-message user";
    userMessage.textContent = question;

    messages.appendChild(userMessage);

    const loading = document.createElement("div");
    loading.className = "chat-message bot";
    loading.textContent = "Thinking...";

    messages.appendChild(loading);

    $("chatInput").value = "";
    messages.scrollTop = messages.scrollHeight;

    try {
        const result = await api("/assistant/chat", {
            method: "POST",
            body: JSON.stringify({ message: question })
        });

        loading.textContent =
            result.response ||
            result.answer ||
            result.reply ||
            result.message ||
            JSON.stringify(result.data || result);

    } catch (error) {
        loading.textContent = "Error: " + error.message;
    }

    messages.scrollTop = messages.scrollHeight;
}

/* ================= START APP ================= */

document.addEventListener("DOMContentLoaded", async () => {
    if ($("today")) {
        $("today").textContent =
            new Date().toLocaleDateString("en-IN");
    }

    await loadDashboard();
});
// ===== SPENDWISE AI FINANCIAL QUESTION BUTTONS =====

async function askFinance(type) {

    const answerBox = document.getElementById("financeAnswer");

    if (!answerBox) return;

    answerBox.innerHTML = "🤖 Analysing your financial data...";

    try {

        let message = "";

        if (type === "today") {
            const r = await fetch("/api/transactions/today");
            const j = await r.json();

            const data = j.data || j;

            message = `
                <strong>📅 Today's Spending</strong><br>
                <span class="answer-amount">
                ₹${Number(data.today_expenses || 0).toLocaleString("en-IN")}
                </span><br>
                Transactions: ${data.transaction_count || 0}
            `;
        }

        else if (type === "monthly") {
            const r = await fetch("/api/analytics/monthly");
            const j = await r.json();

            const rows = j.data || j.monthly_data || j;

            let total = 0;

            if (Array.isArray(rows)) {
                total = rows.reduce((sum, item) =>
                    sum + Number(item.total_expenses || item.expenses || item.amount || 0), 0
                );
            } else {
                total = Number(rows.total_expenses || rows.expenses || 0);
            }

            message = `
                <strong>📊 Monthly Spending</strong><br>
                <span class="answer-amount">
                ₹${total.toLocaleString("en-IN")}
                </span>
            `;
        }

        else if (type === "categories") {
            const r = await fetch("/api/transactions/categories");
            const j = await r.json();

            const data = j.data || j;
            const categories = data.category_spending || {};

            message = "<strong>🛍️ Spending by Category</strong><br>";

            for (const [category, amount] of Object.entries(categories)) {
                message += `${category}: ₹${Number(amount).toLocaleString("en-IN")}<br>`;
            }

            if (!Object.keys(categories).length) {
                message += "No category spending found.";
            }
        }

        else if (type === "balance") {
            const r = await fetch("/api/analytics/summary");
            const j = await r.json();

            const data = j.data || j;

            message = `
                <strong>💰 Financial Balance</strong><br>
                Income: ₹${Number(data.total_income || 0).toLocaleString("en-IN")}<br>
                Expenses: ₹${Number(data.total_expenses || 0).toLocaleString("en-IN")}<br>
                <span class="answer-amount">
                Net Balance: ₹${Number(data.net_balance || 0).toLocaleString("en-IN")}
                </span>
            `;
        }

        else if (type === "budget") {
            const r = await fetch("/api/budgets");
            const j = await r.json();

            const budgets = j.budgets || [];

            message = "<strong>🎯 Your Budgets</strong><br>";

            if (!budgets.length) {
                message += "No budgets created yet.";
            }

            for (const b of budgets) {
                message += `
                    ${b.category}<br>
                    Budget: ₹${Number(b.amount).toLocaleString("en-IN")}<br>
                    Period: ${b.start_date} to ${b.end_date}<br><br>
                `;
            }
        }

        else if (type === "savings") {
            const r = await fetch("/api/savings");
            const j = await r.json();

            const goals = j.goals || [];

            message = "<strong>💎 Savings Progress</strong><br>";

            for (const g of goals) {
                message += `
                    ${g.name}<br>
                    Saved: ₹${Number(g.current_amount).toLocaleString("en-IN")}<br>
                    Target: ₹${Number(g.target_amount).toLocaleString("en-IN")}<br>
                    Progress: ${Number(g.progress_percentage || 0).toFixed(1)}%<br><br>
                `;
            }

            if (!goals.length) {
                message += "No savings goals created.";
            }
        }

        else if (type === "advice") {
            const r = await fetch("/api/transactions/categories");
            const j = await r.json();

            const data = j.data || j;
            const categories = data.category_spending || {};

            const entries = Object.entries(categories)
                .sort((a, b) => Number(b[1]) - Number(a[1]));

            if (entries.length) {
                message = `
                    <strong>🧠 SpendWise Spending Advice</strong><br>
                    Your highest spending category is
                    <strong>${entries[0][0]}</strong>
                    with ₹${Number(entries[0][1]).toLocaleString("en-IN")}.<br>
                    Review this category and reduce unnecessary purchases
                    to improve your savings.
                `;
            } else {
                message = "Add some transactions to receive spending advice.";
            }
        }

        answerBox.innerHTML = message;

    } catch (error) {

        answerBox.innerHTML = `
            ❌ Unable to load financial data.<br>
            Please ensure your Flask backend is running.
        `;

        console.error("SpendWise AI:", error);
    }
}