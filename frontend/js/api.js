// API Configuration and Helper Functions
const API_BASE_URL = '/api/v1';

// Token Management
const TokenManager = {
    getAccessToken() {
        return localStorage.getItem('access_token');
    },

    getRefreshToken() {
        return localStorage.getItem('refresh_token');
    },

    setTokens(accessToken, refreshToken) {
        localStorage.setItem('access_token', accessToken);
        localStorage.setItem('refresh_token', refreshToken);
    },

    clearTokens() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
    },

    isAuthenticated() {
        return !!this.getAccessToken();
    }
};

// API Client
const ApiClient = {
    async request(endpoint, options = {}) {
        const url = `${API_BASE_URL}${endpoint}`;
        const headers = {
            ...options.headers
        };

        if (options.json) {
            headers['Content-Type'] = 'application/json';
        }

        if (options.authenticated !== false && TokenManager.getAccessToken()) {
            headers['Authorization'] = `Bearer ${TokenManager.getAccessToken()}`;
        }

        try {
            const response = await fetch(url, {
                ...options,
                headers
            });

            // Handle 401 - try to refresh token
            if (response.status === 401 && TokenManager.getRefreshToken()) {
                const refreshed = await this.refreshToken();
                if (refreshed) {
                    headers['Authorization'] = `Bearer ${TokenManager.getAccessToken()}`;
                    return fetch(url, { ...options, headers });
                }
            }

            return response;
        } catch (error) {
            console.error('API request failed:', error);
            throw error;
        }
    },

    async refreshToken() {
        try {
            const response = await fetch(`${API_BASE_URL}/auth/refresh`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    refresh_token: TokenManager.getRefreshToken()
                })
            });

            if (response.ok) {
                const data = await response.json();
                TokenManager.setTokens(data.access_token, data.refresh_token);
                return true;
            }
        } catch (error) {
            console.error('Token refresh failed:', error);
        }
        TokenManager.clearTokens();
        return false;
    }
};

// Auth API
const AuthAPI = {
    async signup(email, password, firstName, lastName) {
        const response = await ApiClient.request('/auth/signup', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                email,
                password,
                first_name: firstName,
                last_name: lastName
            }),
            authenticated: false
        });
        return response;
    },

    async login(email, password) {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);

        const response = await ApiClient.request('/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded'
            },
            body: formData,
            authenticated: false
        });
        return response;
    },

    async forgotPassword(email) {
        const response = await ApiClient.request('/auth/forgot-password', {
            method: 'POST',
            json: true,
            body: JSON.stringify({ email }),
            authenticated: false
        });
        return response;
    },

    async resetPassword(token, newPassword) {
        const response = await ApiClient.request('/auth/reset-password', {
            method: 'POST',
            json: true,
            body: JSON.stringify({ token, new_password: newPassword }),
            authenticated: false
        });
        return response;
    },

    logout() {
        TokenManager.clearTokens();
    }
};

// Users API
const UsersAPI = {
    async getCurrentUser() {
        const response = await ApiClient.request('/users/me');
        return response;
    },

    async updateProfile(data) {
        const response = await ApiClient.request('/users/me', {
            method: 'PUT',
            json: true,
            body: JSON.stringify(data)
        });
        return response;
    }
};

// Accounts API
const AccountsAPI = {
    async list() {
        const response = await ApiClient.request('/accounts');
        return response;
    },

    async get(accountId) {
        const response = await ApiClient.request(`/accounts/${accountId}`);
        return response;
    },

    async create(accountType, initialDeposit = '0') {
        const response = await ApiClient.request('/accounts', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                account_type: accountType,
                initial_deposit: initialDeposit
            })
        });
        return response;
    },

    async getBalance(accountId) {
        const response = await ApiClient.request(`/accounts/${accountId}/balance`);
        return response;
    },

    async freeze(accountId) {
        const response = await ApiClient.request(`/accounts/${accountId}/freeze`, {
            method: 'POST'
        });
        return response;
    },

    async unfreeze(accountId) {
        const response = await ApiClient.request(`/accounts/${accountId}/unfreeze`, {
            method: 'POST'
        });
        return response;
    },

    async close(accountId) {
        const response = await ApiClient.request(`/accounts/${accountId}/close`, {
            method: 'POST'
        });
        return response;
    }
};

// Transactions API
const TransactionsAPI = {
    async listByAccount(accountId, skip = 0, limit = 50) {
        const response = await ApiClient.request(
            `/transactions/account/${accountId}?skip=${skip}&limit=${limit}`
        );
        return response;
    },

    async get(transactionId) {
        const response = await ApiClient.request(`/transactions/${transactionId}`);
        return response;
    },

    async deposit(accountId, amount, description = '') {
        const response = await ApiClient.request(`/transactions/deposit/${accountId}`, {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                amount: amount.toString(),
                description
            })
        });
        return response;
    },

    async withdraw(accountId, amount, description = '') {
        const response = await ApiClient.request(`/transactions/withdraw/${accountId}`, {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                amount: amount.toString(),
                description
            })
        });
        return response;
    }
};

// Transfers API
const TransfersAPI = {
    async transfer(fromAccountId, toAccountNumber, amount, description = '') {
        const response = await ApiClient.request('/transfers', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                from_account_id: fromAccountId,
                to_account_number: toAccountNumber,
                amount: amount.toString(),
                description
            })
        });
        return response;
    }
};

// Cards API
const CardsAPI = {
    async list() {
        const response = await ApiClient.request('/cards');
        return response;
    },

    async get(cardId) {
        const response = await ApiClient.request(`/cards/${cardId}`);
        return response;
    },

    async create(accountId, cardType, pin) {
        const response = await ApiClient.request('/cards', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                account_id: accountId,
                card_type: cardType,
                pin
            })
        });
        return response;
    },

    async activate(cardId, pin) {
        const response = await ApiClient.request(`/cards/${cardId}/activate`, {
            method: 'POST',
            json: true,
            body: JSON.stringify({ pin })
        });
        return response;
    },

    async block(cardId) {
        const response = await ApiClient.request(`/cards/${cardId}/block`, {
            method: 'POST'
        });
        return response;
    },

    async unblock(cardId) {
        const response = await ApiClient.request(`/cards/${cardId}/unblock`, {
            method: 'POST'
        });
        return response;
    },

    async changePin(cardId, currentPin, newPin) {
        const response = await ApiClient.request(`/cards/${cardId}/change-pin`, {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                current_pin: currentPin,
                new_pin: newPin
            })
        });
        return response;
    }
};

// Statements API
const StatementsAPI = {
    async listByAccount(accountId) {
        const response = await ApiClient.request(`/statements/account/${accountId}`);
        return response;
    },

    async get(statementId) {
        const response = await ApiClient.request(`/statements/${statementId}`);
        return response;
    },

    async getDetail(statementId) {
        const response = await ApiClient.request(`/statements/${statementId}/detail`);
        return response;
    },

    async generate(accountId, statementType = 'monthly', startDate = null, endDate = null) {
        const body = {
            account_id: accountId,
            statement_type: statementType
        };
        if (startDate) body.start_date = startDate;
        if (endDate) body.end_date = endDate;

        const response = await ApiClient.request('/statements', {
            method: 'POST',
            json: true,
            body: JSON.stringify(body)
        });
        return response;
    }
};

// External Accounts API
const ExternalAccountsAPI = {
    async list() {
        const response = await ApiClient.request('/external-accounts');
        return response;
    },

    async get(externalAccountId) {
        const response = await ApiClient.request(`/external-accounts/${externalAccountId}`);
        return response;
    },

    async create(nickname, bankName, routingNumber, accountNumber, accountType) {
        const response = await ApiClient.request('/external-accounts', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                nickname,
                bank_name: bankName,
                routing_number: routingNumber,
                account_number: accountNumber,
                account_type: accountType
            })
        });
        return response;
    },

    async delete(externalAccountId) {
        const response = await ApiClient.request(`/external-accounts/${externalAccountId}`, {
            method: 'DELETE'
        });
        return response;
    },

    async transfer(fromAccountId, toExternalAccountId, amount, description = '') {
        const response = await ApiClient.request('/external-accounts/transfer', {
            method: 'POST',
            json: true,
            body: JSON.stringify({
                from_account_id: fromAccountId,
                to_external_account_id: toExternalAccountId,
                amount: amount.toString(),
                description
            })
        });
        return response;
    }
};

// Export all APIs
window.TokenManager = TokenManager;
window.AuthAPI = AuthAPI;
window.UsersAPI = UsersAPI;
window.AccountsAPI = AccountsAPI;
window.TransactionsAPI = TransactionsAPI;
window.TransfersAPI = TransfersAPI;
window.CardsAPI = CardsAPI;
window.StatementsAPI = StatementsAPI;
window.ExternalAccountsAPI = ExternalAccountsAPI;
