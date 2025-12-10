const API_URL = 'http://localhost:5000/api';

export async function fetchAPI(endpoint, options = {}) {
    const token = localStorage.getItem('accessToken');
    const headers = { ...options.headers };

    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    // Handle Content-Type for JSON unless it's FormData
    if (!(options.body instanceof FormData)) {
        headers['Content-Type'] = 'application/json';
    }

    const response = await fetch(`${API_URL}${endpoint}`, {
        ...options,
        headers
    });

    if (response.status === 401) {
        // Basic auto-logout on 401 for now (could implement refresh flow here)
        logout();
        return;
    }

    return response;
}

export function saveToken(token) {
    localStorage.setItem('accessToken', token);
}

export function logout() {
    localStorage.removeItem('accessToken');
    localStorage.removeItem('user');
    window.location.href = '/login.html';
}

export function getUser() {
    const u = localStorage.getItem('user');
    return u ? JSON.parse(u) : null;
}

// Redirect if not logged in
export function requireAuth() {
    if (!getUser()) {
        window.location.href = '/login.html';
    }
}

// Redirect if logged in (for login page)
export function requireGuest() {
    if (getUser()) {
        window.location.href = '/dashboard.html';
    }
}
