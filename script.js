
const API_URL = "https://improved-bassoon-gxpr4pqw4v9j2wg5j-8000.app.github.dev";

// Load payment analytics
async function loadAnalytics() {
    try {
        const response = await fetch(`${API_URL}/analytics/`);
        const data = await response.json();

        document.getElementById("total-transactions").textContent =
            data.total_transactions;

        document.getElementById("successful-transactions").textContent =
            data.successful_transactions;

        document.getElementById("total-payment").textContent =
            "₹" + Number(data.total_payment_amount).toFixed(2);

    } catch (error) {
        console.error("Analytics loading failed:", error);
    }
}

// Load account summary
async function loadAccountSummary() {
    try {
        const response = await fetch(`${API_URL}/account-summary/1`);
        const data = await response.json();

        document.getElementById("account-summary").innerHTML = `
            <p><strong>Account ID:</strong> ${data.account_id}</p>
            <p><strong>Owner:</strong> ${data.owner_name}</p>
            <p><strong>Current Balance:</strong> ₹${data.current_balance}</p>
            <p><strong>Total Sent:</strong> ₹${data.total_money_sent}</p>
            <p><strong>Total Received:</strong> ₹${data.total_money_received}</p>
        `;

    } catch (error) {
        document.getElementById("account-summary").textContent =
            "Unable to load account details.";
        console.error("Account loading failed:", error);
    }
}

// Load transaction history
async function loadTransactions() {
    try {
        const response = await fetch(`${API_URL}/transactions/`);
        const data = await response.json();

        let table = `
            <table width="100%" cellpadding="12">
                <tr>
                    <th>ID</th>
                    <th>Sender</th>
                    <th>Receiver</th>
                    <th>Amount</th>
                    <th>Status</th>
                </tr>
        `;

        data.forEach(transaction => {
            table += `
                <tr>
                    <td>${transaction.id}</td>
                    <td>${transaction.sender_id}</td>
                    <td>${transaction.receiver_id}</td>
                    <td>₹${Number(transaction.amount).toFixed(2)}</td>
                    <td>${transaction.status}</td>
                </tr>
            `;
        });

        table += "</table>";

        document.getElementById("transaction-history").innerHTML = table;

    } catch (error) {
        document.getElementById("transaction-history").textContent =
            "Unable to load transactions.";
        console.error("Transaction loading failed:", error);
    }
}

// Load all dashboard data
loadAnalytics();
loadAccountSummary();
loadTransactions();
