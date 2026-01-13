// Main Application Logic
document.addEventListener('DOMContentLoaded', () => {
    App.init();
});

const App = {
    currentUser: null,
    accounts: [],
    currentSection: 'accounts',

    init() {
        this.bindEvents();
        this.checkAuth();
    },

    bindEvents() {
        // Auth tabs
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.switchAuthTab(e.target.dataset.tab));
        });

        // Auth forms
        document.getElementById('login-form').addEventListener('submit', (e) => this.handleLogin(e));
        document.getElementById('signup-form').addEventListener('submit', (e) => this.handleSignup(e));
        document.getElementById('forgot-password-form').addEventListener('submit', (e) => this.handleForgotPassword(e));
        document.getElementById('reset-password-form').addEventListener('submit', (e) => this.handleResetPassword(e));

        // Forgot password links
        document.getElementById('forgot-password-link').addEventListener('click', (e) => {
            e.preventDefault();
            this.showForgotPasswordForm();
        });
        document.getElementById('back-to-login-link').addEventListener('click', (e) => {
            e.preventDefault();
            this.showLoginForm();
        });

        // Logout
        document.getElementById('logout-btn').addEventListener('click', () => this.handleLogout());

        // Navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.switchSection(e.target.dataset.section));
        });

        // Account actions
        document.getElementById('new-account-btn').addEventListener('click', () => this.showNewAccountModal());

        // Transaction actions
        document.getElementById('deposit-btn').addEventListener('click', () => this.showDepositModal());
        document.getElementById('withdraw-btn').addEventListener('click', () => this.showWithdrawModal());
        document.getElementById('transaction-account-select').addEventListener('change', (e) => {
            if (e.target.value) this.handleTransactionAccountSelect(e.target.value);
        });

        // Transfer form
        document.getElementById('transfer-form').addEventListener('submit', (e) => this.handleTransfer(e));

        // Card actions
        document.getElementById('new-card-btn').addEventListener('click', () => this.showNewCardModal());

        // Statement actions
        document.getElementById('generate-statement-btn').addEventListener('click', () => this.showGenerateStatementModal());
        document.getElementById('statement-account-select').addEventListener('change', (e) => {
            if (e.target.value) this.loadStatements(e.target.value);
        });

        // External account actions
        document.getElementById('link-external-btn').addEventListener('click', () => this.showLinkExternalAccountModal());

        // Modal close
        document.querySelector('.modal-close').addEventListener('click', () => this.closeModal());
        document.getElementById('modal-overlay').addEventListener('click', (e) => {
            if (e.target.id === 'modal-overlay') this.closeModal();
        });
    },

    // Auth Methods
    checkAuth() {
        // Check for password reset token in URL
        const urlParams = new URLSearchParams(window.location.search);
        const resetToken = urlParams.get('token');

        if (resetToken) {
            this.showResetPasswordForm(resetToken);
            return;
        }

        if (TokenManager.isAuthenticated()) {
            this.loadDashboard();
        } else {
            this.showAuth();
        }
    },

    showAuth() {
        document.getElementById('auth-container').classList.remove('hidden');
        document.getElementById('dashboard-container').classList.add('hidden');
    },

    showDashboard() {
        document.getElementById('auth-container').classList.add('hidden');
        document.getElementById('dashboard-container').classList.remove('hidden');
    },

    switchAuthTab(tab) {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tab);
        });
        document.getElementById('login-form').classList.toggle('hidden', tab !== 'login');
        document.getElementById('signup-form').classList.toggle('hidden', tab !== 'signup');
        document.getElementById('forgot-password-form').classList.add('hidden');
        document.getElementById('reset-password-form').classList.add('hidden');
        document.getElementById('login-error').textContent = '';
        document.getElementById('signup-error').textContent = '';
    },

    showLoginForm() {
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === 'login');
        });
        document.getElementById('login-form').classList.remove('hidden');
        document.getElementById('signup-form').classList.add('hidden');
        document.getElementById('forgot-password-form').classList.add('hidden');
        document.getElementById('reset-password-form').classList.add('hidden');
        document.getElementById('forgot-password-message').textContent = '';
    },

    showForgotPasswordForm() {
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById('login-form').classList.add('hidden');
        document.getElementById('signup-form').classList.add('hidden');
        document.getElementById('forgot-password-form').classList.remove('hidden');
        document.getElementById('reset-password-form').classList.add('hidden');
    },

    showResetPasswordForm(token) {
        this.resetToken = token;
        this.showAuth();
        document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
        document.getElementById('login-form').classList.add('hidden');
        document.getElementById('signup-form').classList.add('hidden');
        document.getElementById('forgot-password-form').classList.add('hidden');
        document.getElementById('reset-password-form').classList.remove('hidden');
    },

    async handleForgotPassword(e) {
        e.preventDefault();
        const email = document.getElementById('forgot-email').value;
        const messageDiv = document.getElementById('forgot-password-message');

        try {
            const response = await AuthAPI.forgotPassword(email);
            const data = await response.json();

            if (response.ok) {
                messageDiv.className = 'message success';
                messageDiv.textContent = data.message + ' Check the server console for the reset link.';
            } else {
                messageDiv.className = 'message error';
                messageDiv.textContent = data.detail || 'Failed to send reset link';
            }
        } catch (error) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Connection error';
        }
    },

    async handleResetPassword(e) {
        e.preventDefault();
        const newPassword = document.getElementById('new-password').value;
        const confirmPassword = document.getElementById('confirm-new-password').value;
        const messageDiv = document.getElementById('reset-password-message');

        if (newPassword !== confirmPassword) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Passwords do not match';
            return;
        }

        try {
            const response = await AuthAPI.resetPassword(this.resetToken, newPassword);
            const data = await response.json();

            if (response.ok) {
                messageDiv.className = 'message success';
                messageDiv.textContent = data.message;
                // Clear the token from URL
                window.history.replaceState({}, document.title, window.location.pathname);
                // Redirect to login after a delay
                setTimeout(() => {
                    this.showLoginForm();
                }, 2000);
            } else {
                messageDiv.className = 'message error';
                messageDiv.textContent = data.detail || 'Failed to reset password';
            }
        } catch (error) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Connection error';
        }
    },

    async handleLogin(e) {
        e.preventDefault();
        const email = document.getElementById('login-email').value;
        const password = document.getElementById('login-password').value;
        const errorDiv = document.getElementById('login-error');

        try {
            const response = await AuthAPI.login(email, password);
            if (response.ok) {
                const data = await response.json();
                TokenManager.setTokens(data.access_token, data.refresh_token);
                this.loadDashboard();
            } else {
                const error = await response.json();
                errorDiv.textContent = error.detail || 'Login failed';
            }
        } catch (error) {
            errorDiv.textContent = 'Connection error. Please try again.';
        }
    },

    async handleSignup(e) {
        e.preventDefault();
        const email = document.getElementById('signup-email').value;
        const firstName = document.getElementById('signup-first-name').value;
        const lastName = document.getElementById('signup-last-name').value;
        const password = document.getElementById('signup-password').value;
        const confirmPassword = document.getElementById('signup-confirm-password').value;
        const errorDiv = document.getElementById('signup-error');

        if (password !== confirmPassword) {
            errorDiv.textContent = 'Passwords do not match';
            return;
        }

        try {
            const response = await AuthAPI.signup(email, password, firstName, lastName);
            if (response.ok) {
                this.switchAuthTab('login');
                document.getElementById('login-email').value = email;
                document.getElementById('login-error').textContent = '';
                alert('Account created successfully! Please login.');
            } else {
                const error = await response.json();
                errorDiv.textContent = error.detail?.[0]?.msg || error.detail || 'Signup failed';
            }
        } catch (error) {
            errorDiv.textContent = 'Connection error. Please try again.';
        }
    },

    handleLogout() {
        AuthAPI.logout();
        this.currentUser = null;
        this.accounts = [];
        this.showAuth();
        document.getElementById('login-form').reset();
        document.getElementById('signup-form').reset();
    },

    // Dashboard Methods
    async loadDashboard() {
        this.showDashboard();
        await this.loadUserInfo();
        await this.loadAccounts();
        this.switchSection('accounts');
    },

    async loadUserInfo() {
        try {
            const response = await UsersAPI.getCurrentUser();
            if (response.ok) {
                this.currentUser = await response.json();
                document.getElementById('user-name').textContent =
                    `${this.currentUser.first_name} ${this.currentUser.last_name}`;
            }
        } catch (error) {
            console.error('Failed to load user info:', error);
        }
    },

    switchSection(section) {
        this.currentSection = section;

        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.section === section);
        });

        document.querySelectorAll('.dashboard-section').forEach(sec => {
            sec.classList.add('hidden');
        });
        document.getElementById(`${section}-section`).classList.remove('hidden');

        // Load section-specific data
        switch (section) {
            case 'accounts':
                this.loadAccounts();
                this.loadExternalAccounts();
                break;
            case 'transactions':
                this.loadExternalAccountsAndUpdateSelects();
                break;
            case 'transfer':
                this.loadExternalAccountsForTransfer();
                break;
            case 'cards':
                this.loadCards();
                break;
            case 'statements':
                this.updateAccountSelects();
                break;
        }
    },

    async loadExternalAccountsAndUpdateSelects() {
        // Fetch external accounts then update all selects
        try {
            const response = await ExternalAccountsAPI.list();
            if (response.ok) {
                this.externalAccounts = await response.json();
            }
        } catch (error) {
            // Ignore errors, just use existing list
        }
        this.updateAccountSelects();
    },

    async loadExternalAccountsForTransfer() {
        // Always fetch external accounts to ensure dropdown is up to date
        try {
            const response = await ExternalAccountsAPI.list();
            if (response.ok) {
                this.externalAccounts = await response.json();
            }
        } catch (error) {
            // Ignore errors, just use existing list
        }
        this.updateAccountSelects();
    },

    // Accounts
    async loadAccounts() {
        const container = document.getElementById('accounts-list');
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

        try {
            const response = await AccountsAPI.list();
            if (response.ok) {
                this.accounts = await response.json();
                this.renderAccounts();
            }
        } catch (error) {
            container.innerHTML = '<div class="empty-state"><h3>Error loading accounts</h3></div>';
        }
    },

    renderAccounts() {
        const container = document.getElementById('accounts-list');

        if (this.accounts.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No accounts yet</h3>
                    <p>Create your first account to get started</p>
                </div>
            `;
            return;
        }

        container.innerHTML = this.accounts.map(account => `
            <div class="account-card">
                <div class="account-card-header">
                    <span class="account-type">${account.account_type}</span>
                    <span class="account-status ${account.status}">${account.status}</span>
                </div>
                <div class="account-number">Account: ${account.account_number}</div>
                <div class="account-balance">$${parseFloat(account.balance).toLocaleString('en-US', {minimumFractionDigits: 2})}</div>
                <div class="account-actions">
                    ${account.status === 'active' ? `
                        <button class="btn btn-small btn-warning" onclick="App.freezeAccount(${account.id})">Freeze</button>
                    ` : account.status === 'frozen' ? `
                        <button class="btn btn-small btn-success" onclick="App.unfreezeAccount(${account.id})">Unfreeze</button>
                    ` : ''}
                    ${account.status !== 'closed' ? `
                        <button class="btn btn-small btn-secondary" onclick="App.viewAccountDetails(${account.id})">Details</button>
                    ` : ''}
                </div>
            </div>
        `).join('');
    },

    showNewAccountModal() {
        const html = `
            <h3>Create New Account</h3>
            <p class="modal-subtitle">Open a new bank account. You can make an initial deposit now or fund it later.</p>
            <form id="new-account-form">
                <div class="form-group">
                    <label for="account-type">Account Type</label>
                    <select id="account-type" class="select-input" required>
                        <option value="checking">Checking</option>
                        <option value="savings">Savings</option>
                        <option value="money_market">Money Market</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="initial-deposit">Initial Deposit</label>
                    <input type="number" id="initial-deposit" step="0.01" min="0" value="0" placeholder="$0.00">
                </div>
                <button type="submit" class="btn btn-primary">Create Account</button>
                <div id="new-account-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('new-account-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const accountType = document.getElementById('account-type').value;
            const initialDeposit = document.getElementById('initial-deposit').value || '0';
            const messageDiv = document.getElementById('new-account-message');

            try {
                const response = await AccountsAPI.create(accountType, initialDeposit);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Account created successfully!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadAccounts();
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Failed to create account';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    async freezeAccount(accountId) {
        if (confirm('Are you sure you want to freeze this account?')) {
            const response = await AccountsAPI.freeze(accountId);
            if (response.ok) {
                this.loadAccounts();
            } else {
                alert('Failed to freeze account');
            }
        }
    },

    async unfreezeAccount(accountId) {
        const response = await AccountsAPI.unfreeze(accountId);
        if (response.ok) {
            this.loadAccounts();
        } else {
            alert('Failed to unfreeze account');
        }
    },

    async viewAccountDetails(accountId) {
        const account = this.accounts.find(a => a.id === accountId);
        if (!account) return;

        const html = `
            <h3>Account Details</h3>
            <div class="account-details">
                <p><strong>Account Number:</strong> ${account.account_number}</p>
                <p><strong>Type:</strong> ${account.account_type}</p>
                <p><strong>Status:</strong> ${account.status}</p>
                <p><strong>Balance:</strong> $${parseFloat(account.balance).toFixed(2)}</p>
                <p><strong>Created:</strong> ${new Date(account.created_at).toLocaleDateString()}</p>
            </div>
            ${account.status === 'active' && parseFloat(account.balance) === 0 ? `
                <button class="btn btn-danger" onclick="App.closeAccount(${account.id})" style="margin-top: 20px;">Close Account</button>
            ` : ''}
        `;
        this.showModal(html);
    },

    async closeAccount(accountId) {
        if (confirm('Are you sure you want to close this account? This action cannot be undone.')) {
            const response = await AccountsAPI.close(accountId);
            if (response.ok) {
                this.closeModal();
                this.loadAccounts();
            } else {
                const error = await response.json();
                alert(error.detail || 'Failed to close account');
            }
        }
    },

    // Transactions
    updateAccountSelects() {
        const activeAccounts = this.accounts.filter(a => a.status === 'active');

        // Internal accounts options
        const internalOptions = activeAccounts.map(a =>
            `<option value="internal:${a.id}">${a.account_type} - ${a.account_number} ($${parseFloat(a.balance).toFixed(2)})</option>`
        ).join('');

        // External accounts options
        const externalOptions = this.externalAccounts.map(acc =>
            `<option value="external:${acc.id}">External - ${acc.routing_number} / ${acc.account_number_masked} (${acc.account_type})</option>`
        ).join('');

        let html = '<option value="">Select Account</option>';
        if (internalOptions) {
            html += `<optgroup label="Your Accounts">${internalOptions}</optgroup>`;
        }
        if (externalOptions) {
            html += `<optgroup label="External Accounts">${externalOptions}</optgroup>`;
        }

        // Update transaction and statement selects
        const transactionSelect = document.getElementById('transaction-account-select');
        const statementSelect = document.getElementById('statement-account-select');

        if (transactionSelect) {
            transactionSelect.innerHTML = html;
        }
        if (statementSelect) {
            statementSelect.innerHTML = html;
        }

        // Update transfer dropdowns with both internal and external accounts
        this.updateTransferSelects();
    },

    updateTransferSelects() {
        const activeAccounts = this.accounts.filter(a => a.status === 'active');

        // Internal accounts options
        const internalOptions = activeAccounts.map(a =>
            `<option value="internal:${a.id}:${a.account_number}">${a.account_type} - ${a.account_number} ($${parseFloat(a.balance).toFixed(2)})</option>`
        ).join('');

        // External accounts options
        const externalOptions = this.externalAccounts.map(acc =>
            `<option value="external:${acc.id}">External - ${acc.routing_number} / ${acc.account_number_masked} (${acc.account_type})</option>`
        ).join('');

        let html = '<option value="">Select Account</option>';
        if (internalOptions) {
            html += `<optgroup label="Your Accounts">${internalOptions}</optgroup>`;
        }
        if (externalOptions) {
            html += `<optgroup label="External Accounts">${externalOptions}</optgroup>`;
        }

        // Update both From and To dropdowns
        const transferFromSelect = document.getElementById('transfer-from');
        const transferToSelect = document.getElementById('transfer-to');

        if (transferFromSelect) {
            transferFromSelect.innerHTML = html;
        }
        if (transferToSelect) {
            transferToSelect.innerHTML = html;
        }
    },

    handleTransactionAccountSelect(value) {
        const container = document.getElementById('transactions-list');
        const [type, id] = value.split(':');

        if (type === 'external') {
            container.innerHTML = '<div class="empty-state"><h3>External Account</h3><p>Transaction history is not available for external accounts.</p></div>';
            return;
        }

        this.loadTransactions(id);
    },

    async loadTransactions(accountId) {
        const container = document.getElementById('transactions-list');
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

        try {
            const response = await TransactionsAPI.listByAccount(accountId);
            if (response.ok) {
                const data = await response.json();
                this.renderTransactions(data.transactions);
            } else {
                container.innerHTML = '<div class="empty-state"><h3>Error loading transactions</h3></div>';
            }
        } catch (error) {
            container.innerHTML = '<div class="empty-state"><h3>Error loading transactions</h3></div>';
        }
    },

    renderTransactions(transactions) {
        const container = document.getElementById('transactions-list');

        if (transactions.length === 0) {
            container.innerHTML = '<div class="empty-state"><h3>No Transactions to Display</h3></div>';
            return;
        }

        container.innerHTML = `
            <div class="transaction-row header">
                <span>Date</span>
                <span>Type</span>
                <span>Description</span>
                <span>Amount</span>
            </div>
            ${transactions.map(t => `
                <div class="transaction-row">
                    <span>${new Date(t.created_at).toLocaleDateString()}</span>
                    <span><span class="transaction-type ${t.transaction_type}">${t.transaction_type.replace('_', ' ')}</span></span>
                    <span>${t.description || '-'}</span>
                    <span class="transaction-amount ${['deposit', 'transfer_in'].includes(t.transaction_type) ? 'positive' : 'negative'}">
                        ${['deposit', 'transfer_in'].includes(t.transaction_type) ? '+' : '-'}$${parseFloat(t.amount).toFixed(2)}
                    </span>
                </div>
            `).join('')}
        `;
    },

    showDepositModal() {
        const selectValue = document.getElementById('transaction-account-select').value;
        if (!selectValue) {
            alert('Please select an account first');
            return;
        }

        const [type, id] = selectValue.split(':');
        if (type === 'external') {
            alert('Cannot deposit to external accounts. External accounts are at other banks.');
            return;
        }

        const accountId = id;
        const account = this.accounts.find(a => a.id == accountId);
        const html = `
            <h3>Make a Deposit</h3>
            <p class="modal-subtitle">Add funds to your ${account?.account_type || ''} account.</p>
            <form id="deposit-form">
                <div class="form-group">
                    <label for="deposit-amount">Amount</label>
                    <input type="number" id="deposit-amount" step="0.01" min="0.01" placeholder="$0.00" required>
                </div>
                <div class="form-group">
                    <label for="deposit-description">Description (optional)</label>
                    <input type="text" id="deposit-description" placeholder="e.g., Paycheck, Gift">
                </div>
                <button type="submit" class="btn btn-success">Deposit Funds</button>
                <div id="deposit-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('deposit-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const amount = document.getElementById('deposit-amount').value;
            const description = document.getElementById('deposit-description').value;
            const messageDiv = document.getElementById('deposit-message');

            try {
                const response = await TransactionsAPI.deposit(accountId, amount, description);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Deposit successful!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadAccounts();
                        this.loadTransactions(accountId);
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    // Handle validation errors properly
                    if (error.detail && Array.isArray(error.detail)) {
                        messageDiv.textContent = error.detail.map(e => e.msg).join(', ');
                    } else {
                        messageDiv.textContent = error.detail || 'Deposit failed';
                    }
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    showWithdrawModal() {
        const selectValue = document.getElementById('transaction-account-select').value;
        if (!selectValue) {
            alert('Please select an account first');
            return;
        }

        const [type, id] = selectValue.split(':');
        if (type === 'external') {
            alert('Cannot withdraw from external accounts. External accounts are at other banks.');
            return;
        }

        const accountId = id;
        const account = this.accounts.find(a => a.id == accountId);
        const html = `
            <h3>Make a Withdrawal</h3>
            <p class="modal-subtitle">Withdraw funds from your ${account?.account_type || ''} account.</p>
            <form id="withdraw-form">
                <div class="form-group">
                    <label for="withdraw-amount">Amount</label>
                    <input type="number" id="withdraw-amount" step="0.01" min="0.01" placeholder="$0.00" required>
                </div>
                <div class="form-group">
                    <label for="withdraw-description">Description (optional)</label>
                    <input type="text" id="withdraw-description" placeholder="e.g., ATM, Bills">
                </div>
                <button type="submit" class="btn btn-warning">Withdraw Funds</button>
                <div id="withdraw-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('withdraw-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const amount = document.getElementById('withdraw-amount').value;
            const description = document.getElementById('withdraw-description').value;
            const messageDiv = document.getElementById('withdraw-message');

            try {
                const response = await TransactionsAPI.withdraw(accountId, amount, description);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Withdrawal successful!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadAccounts();
                        this.loadTransactions(accountId);
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    // Handle validation errors properly
                    if (error.detail && Array.isArray(error.detail)) {
                        messageDiv.textContent = error.detail.map(e => e.msg).join(', ');
                    } else {
                        messageDiv.textContent = error.detail || 'Withdrawal failed';
                    }
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    // Transfers
    async handleTransfer(e) {
        e.preventDefault();
        const fromValue = document.getElementById('transfer-from').value;
        const toValue = document.getElementById('transfer-to').value;
        const amount = document.getElementById('transfer-amount').value;
        const description = document.getElementById('transfer-description').value;
        const messageDiv = document.getElementById('transfer-message');

        if (!fromValue) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Please select a source account';
            return;
        }

        if (!toValue) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Please select a destination account';
            return;
        }

        // Parse from and to values
        const fromParts = fromValue.split(':');
        const toParts = toValue.split(':');
        const fromType = fromParts[0];
        const toType = toParts[0];

        // Only allow transfers FROM internal accounts
        if (fromType === 'external') {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Cannot transfer from an external account. External accounts are for receiving transfers only.';
            return;
        }

        const fromAccountId = fromParts[1];

        try {
            let response;

            if (toType === 'external') {
                // Internal to External transfer
                const toExternalId = toParts[1];
                response = await ExternalAccountsAPI.transfer(fromAccountId, toExternalId, amount, description);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'External transfer initiated! It may take 1-3 business days.';
                    document.getElementById('transfer-form').reset();
                    this.loadAccounts();
                    this.updateTransferSelects();
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Transfer failed';
                }
            } else {
                // Internal to Internal transfer
                const toAccountNumber = toParts[2];
                response = await TransfersAPI.transfer(fromAccountId, toAccountNumber, amount, description);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Transfer successful!';
                    document.getElementById('transfer-form').reset();
                    this.loadAccounts();
                    this.updateTransferSelects();
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Transfer failed';
                }
            }
        } catch (error) {
            messageDiv.className = 'message error';
            messageDiv.textContent = 'Connection error';
        }
    },

    // Cards
    async loadCards() {
        const container = document.getElementById('cards-list');
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

        try {
            const response = await CardsAPI.list();
            if (response.ok) {
                const cards = await response.json();
                this.renderCards(cards);
            }
        } catch (error) {
            container.innerHTML = '<div class="empty-state"><h3>Error loading cards</h3></div>';
        }
    },

    renderCards(cards) {
        const container = document.getElementById('cards-list');

        if (cards.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No cards yet</h3>
                    <p>Request a card to get started</p>
                </div>
            `;
            return;
        }

        container.innerHTML = cards.map(card => `
            <div class="card-item">
                <span class="card-type-badge">${card.card_type}</span>
                <span class="card-status-badge ${card.status}">${card.status}</span>
                <div class="card-number">**** **** **** ${card.card_number_last_four}</div>
                <div class="card-details">
                    <div>
                        <div class="card-detail-label">Expires</div>
                        <div class="card-detail-value">${card.expiry_date}</div>
                    </div>
                    <div>
                        <div class="card-detail-label">Daily Limit</div>
                        <div class="card-detail-value">$${parseFloat(card.daily_limit).toLocaleString()}</div>
                    </div>
                </div>
                <div class="card-actions">
                    ${card.status === 'inactive' ? `
                        <button class="btn btn-success" onclick="App.showActivateCardModal(${card.id})">Activate</button>
                    ` : ''}
                    ${card.status === 'active' ? `
                        <button class="btn btn-danger" onclick="App.blockCard(${card.id})">Block</button>
                        <button class="btn btn-secondary" onclick="App.showChangePinModal(${card.id})">Change PIN</button>
                    ` : ''}
                    ${card.status === 'blocked' ? `
                        <button class="btn btn-success" onclick="App.unblockCard(${card.id})">Unblock</button>
                    ` : ''}
                </div>
            </div>
        `).join('');
    },

    showNewCardModal() {
        const activeAccounts = this.accounts.filter(a => a.status === 'active');
        if (activeAccounts.length === 0) {
            alert('You need an active account to request a card');
            return;
        }

        const html = `
            <h3>Request New Card</h3>
            <p class="modal-subtitle">Choose an account and card type. You'll need to activate the card after it's issued.</p>
            <form id="new-card-form">
                <div class="form-group">
                    <label for="card-account">Link to Account</label>
                    <select id="card-account" class="select-input" required>
                        ${activeAccounts.map(a => `
                            <option value="${a.id}">${a.account_type} - ${a.account_number}</option>
                        `).join('')}
                    </select>
                </div>
                <div class="form-group">
                    <label for="card-type">Card Type</label>
                    <select id="card-type" class="select-input" required>
                        <option value="debit">Debit Card</option>
                        <option value="credit">Credit Card</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="card-pin">Set PIN</label>
                    <input type="password" id="card-pin" pattern="[0-9]{4}" maxlength="4" placeholder="Enter 4-digit PIN" required>
                </div>
                <button type="submit" class="btn btn-primary">Request Card</button>
                <div id="new-card-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('new-card-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const accountId = document.getElementById('card-account').value;
            const cardType = document.getElementById('card-type').value;
            const pin = document.getElementById('card-pin').value;
            const messageDiv = document.getElementById('new-card-message');

            try {
                const response = await CardsAPI.create(accountId, cardType, pin);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Card requested successfully!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadCards();
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Failed to request card';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    showActivateCardModal(cardId) {
        const html = `
            <h3>Activate Card</h3>
            <p class="modal-subtitle">Enter your 4-digit PIN to activate this card and start using it.</p>
            <form id="activate-card-form">
                <div class="form-group">
                    <label for="activate-pin">PIN</label>
                    <input type="password" id="activate-pin" pattern="[0-9]{4}" maxlength="4" placeholder="Enter 4-digit PIN" required>
                </div>
                <button type="submit" class="btn btn-success">Activate Card</button>
                <div id="activate-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('activate-card-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const pin = document.getElementById('activate-pin').value;
            const messageDiv = document.getElementById('activate-message');

            try {
                const response = await CardsAPI.activate(cardId, pin);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Card activated!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadCards();
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Activation failed';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    async blockCard(cardId) {
        if (confirm('Are you sure you want to block this card?')) {
            const response = await CardsAPI.block(cardId);
            if (response.ok) {
                this.loadCards();
            } else {
                alert('Failed to block card');
            }
        }
    },

    async unblockCard(cardId) {
        const response = await CardsAPI.unblock(cardId);
        if (response.ok) {
            this.loadCards();
        } else {
            alert('Failed to unblock card');
        }
    },

    showChangePinModal(cardId) {
        const html = `
            <h3>Change PIN</h3>
            <p class="modal-subtitle">For security, enter your current PIN before setting a new one.</p>
            <form id="change-pin-form">
                <div class="form-group">
                    <label for="current-pin">Current PIN</label>
                    <input type="password" id="current-pin" pattern="[0-9]{4}" maxlength="4" placeholder="Enter current PIN" required>
                </div>
                <div class="form-group">
                    <label for="new-pin">New PIN</label>
                    <input type="password" id="new-pin" pattern="[0-9]{4}" maxlength="4" placeholder="Enter new PIN" required>
                </div>
                <button type="submit" class="btn btn-primary">Update PIN</button>
                <div id="change-pin-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('change-pin-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const currentPin = document.getElementById('current-pin').value;
            const newPin = document.getElementById('new-pin').value;
            const messageDiv = document.getElementById('change-pin-message');

            try {
                const response = await CardsAPI.changePin(cardId, currentPin, newPin);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'PIN changed successfully!';
                    setTimeout(() => this.closeModal(), 1500);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Failed to change PIN';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    // Statements
    async loadStatements(accountId) {
        const container = document.getElementById('statements-list');
        container.innerHTML = '<div class="loading"><div class="spinner"></div></div>';

        try {
            const response = await StatementsAPI.listByAccount(accountId);
            if (response.ok) {
                const statements = await response.json();
                this.renderStatements(statements);
            }
        } catch (error) {
            container.innerHTML = '<div class="empty-state"><h3>Error loading statements</h3></div>';
        }
    },

    renderStatements(statements) {
        const container = document.getElementById('statements-list');

        if (statements.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No statements yet</h3>
                    <p>Generate a statement to view your account history</p>
                </div>
            `;
            return;
        }

        container.innerHTML = statements.map(s => `
            <div class="statement-item">
                <div class="statement-info">
                    <h4>${s.statement_type.charAt(0).toUpperCase() + s.statement_type.slice(1)} Statement</h4>
                    <p>${new Date(s.start_date).toLocaleDateString()} - ${new Date(s.end_date).toLocaleDateString()}</p>
                </div>
                <div class="statement-summary">
                    <div class="balance">$${parseFloat(s.ending_balance).toFixed(2)}</div>
                    <button class="btn btn-small btn-secondary" onclick="App.viewStatementDetail(${s.id})">View Details</button>
                </div>
            </div>
        `).join('');
    },

    showGenerateStatementModal() {
        const activeAccounts = this.accounts.filter(a => a.status !== 'closed');
        if (activeAccounts.length === 0) {
            alert('You need an account to generate a statement');
            return;
        }

        const html = `
            <h3>Generate Statement</h3>
            <form id="generate-statement-form">
                <div class="form-group">
                    <label for="gen-statement-account">Account</label>
                    <select id="gen-statement-account" class="select-input" required>
                        ${activeAccounts.map(a => `
                            <option value="${a.id}">${a.account_type} - ${a.account_number}</option>
                        `).join('')}
                    </select>
                </div>
                <div class="form-group">
                    <label for="statement-type">Statement Type</label>
                    <select id="statement-type" class="select-input" required>
                        <option value="monthly">Monthly</option>
                        <option value="quarterly">Quarterly</option>
                        <option value="annual">Annual</option>
                        <option value="custom">Custom Range</option>
                    </select>
                </div>
                <div id="custom-date-range" class="hidden">
                    <div class="form-group">
                        <label for="start-date">Start Date</label>
                        <input type="date" id="start-date">
                    </div>
                    <div class="form-group">
                        <label for="end-date">End Date</label>
                        <input type="date" id="end-date">
                    </div>
                </div>
                <button type="submit" class="btn btn-primary">Generate</button>
                <div id="generate-statement-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('statement-type').addEventListener('change', (e) => {
            document.getElementById('custom-date-range').classList.toggle('hidden', e.target.value !== 'custom');
        });

        document.getElementById('generate-statement-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const accountId = document.getElementById('gen-statement-account').value;
            const statementType = document.getElementById('statement-type').value;
            const startDate = document.getElementById('start-date').value || null;
            const endDate = document.getElementById('end-date').value || null;
            const messageDiv = document.getElementById('generate-statement-message');

            try {
                const response = await StatementsAPI.generate(accountId, statementType, startDate, endDate);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'Statement generated!';
                    setTimeout(() => {
                        this.closeModal();
                        document.getElementById('statement-account-select').value = accountId;
                        this.loadStatements(accountId);
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Failed to generate statement';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    async viewStatementDetail(statementId) {
        try {
            const response = await StatementsAPI.getDetail(statementId);
            if (response.ok) {
                const detail = await response.json();
                const html = `
                    <h3>Statement Details</h3>
                    <div class="statement-detail">
                        <p><strong>Period:</strong> ${new Date(detail.start_date).toLocaleDateString()} - ${new Date(detail.end_date).toLocaleDateString()}</p>
                        <p><strong>Opening Balance:</strong> $${parseFloat(detail.opening_balance).toFixed(2)}</p>
                        <p><strong>Closing Balance:</strong> $${parseFloat(detail.ending_balance).toFixed(2)}</p>
                        <p><strong>Total Deposits:</strong> $${parseFloat(detail.total_deposits).toFixed(2)}</p>
                        <p><strong>Total Withdrawals:</strong> $${parseFloat(detail.total_withdrawals).toFixed(2)}</p>
                        <p><strong>Transaction Count:</strong> ${detail.transaction_count}</p>
                    </div>
                    <h4 style="margin-top: 20px;">Transactions</h4>
                    <div class="transactions-table" style="margin-top: 10px;">
                        ${detail.transactions && detail.transactions.length > 0 ? `
                            <div class="transaction-row header">
                                <span>Date</span>
                                <span>Type</span>
                                <span>Amount</span>
                            </div>
                            ${detail.transactions.map(t => `
                                <div class="transaction-row">
                                    <span>${new Date(t.created_at).toLocaleDateString()}</span>
                                    <span>${t.transaction_type}</span>
                                    <span>$${parseFloat(t.amount).toFixed(2)}</span>
                                </div>
                            `).join('')}
                        ` : '<p style="padding: 15px;">No transactions in this period</p>'}
                    </div>
                `;
                this.showModal(html);
            }
        } catch (error) {
            alert('Failed to load statement details');
        }
    },

    // External Accounts
    externalAccounts: [],

    async loadExternalAccounts() {
        const container = document.getElementById('external-accounts-list');

        try {
            const response = await ExternalAccountsAPI.list();
            if (response.ok) {
                this.externalAccounts = await response.json();
                this.renderExternalAccounts();
            }
        } catch (error) {
            container.innerHTML = '';
        }
    },

    renderExternalAccounts() {
        const container = document.getElementById('external-accounts-list');

        if (this.externalAccounts.length === 0) {
            container.innerHTML = '';
            return;
        }

        container.innerHTML = `
            <h3 class="external-accounts-header">External Accounts</h3>
            <div class="external-accounts-grid">
                ${this.externalAccounts.map(acc => `
                    <div class="external-account-item">
                        <div class="external-account-info">
                            <p class="account-details">
                                <span>Routing: ${acc.routing_number}</span>
                                <span>Account: ${acc.account_number_masked}</span>
                            </p>
                            <span class="account-type-badge">${acc.account_type}</span>
                        </div>
                        <div class="external-account-actions">
                            <button class="btn btn-danger btn-small" onclick="App.deleteExternalAccount(${acc.id})">Remove</button>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    },

    showLinkExternalAccountModal() {
        const html = `
            <h3>Link External Account</h3>
            <form id="link-external-form">
                <div class="form-group">
                    <label for="ext-routing">Routing Number</label>
                    <input type="text" id="ext-routing" required pattern="[0-9]{9}" maxlength="9" placeholder="9-digit routing number">
                </div>
                <div class="form-group">
                    <label for="ext-account">Account Number</label>
                    <input type="text" id="ext-account" required minlength="4" maxlength="20" placeholder="Account number">
                </div>
                <div class="form-group">
                    <label>Account Type</label>
                    <div class="radio-group">
                        <label class="radio-label">
                            <input type="radio" name="ext-type" value="checking" checked>
                            <span>Checking</span>
                        </label>
                        <label class="radio-label">
                            <input type="radio" name="ext-type" value="savings">
                            <span>Savings</span>
                        </label>
                    </div>
                </div>
                <button type="submit" class="btn btn-primary">Link Account</button>
                <div id="link-external-message" class="message"></div>
            </form>
        `;
        this.showModal(html);

        document.getElementById('link-external-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const routingNumber = document.getElementById('ext-routing').value;
            const accountNumber = document.getElementById('ext-account').value;
            const accountType = document.querySelector('input[name="ext-type"]:checked').value;
            const messageDiv = document.getElementById('link-external-message');

            // Generate a simple nickname from routing and account type
            const nickname = `External ${accountType} ****${accountNumber.slice(-4)}`;
            const bankName = 'External Bank';

            try {
                const response = await ExternalAccountsAPI.create(nickname, bankName, routingNumber, accountNumber, accountType);
                if (response.ok) {
                    messageDiv.className = 'message success';
                    messageDiv.textContent = 'External account linked successfully!';
                    setTimeout(() => {
                        this.closeModal();
                        this.loadExternalAccounts();
                    }, 1000);
                } else {
                    const error = await response.json();
                    messageDiv.className = 'message error';
                    messageDiv.textContent = error.detail || 'Failed to link account';
                }
            } catch (error) {
                messageDiv.className = 'message error';
                messageDiv.textContent = 'Connection error';
            }
        });
    },

    async deleteExternalAccount(externalAccountId) {
        if (confirm('Are you sure you want to remove this external account?')) {
            try {
                const response = await ExternalAccountsAPI.delete(externalAccountId);
                if (response.ok || response.status === 204) {
                    this.loadExternalAccounts();
                } else {
                    alert('Failed to remove external account');
                }
            } catch (error) {
                alert('Connection error');
            }
        }
    },

    // Modal Methods
    showModal(html) {
        document.getElementById('modal-body').innerHTML = html;
        document.getElementById('modal-overlay').classList.remove('hidden');
    },

    closeModal() {
        document.getElementById('modal-overlay').classList.add('hidden');
        document.getElementById('modal-body').innerHTML = '';
    }
};

// Make App globally available
window.App = App;
