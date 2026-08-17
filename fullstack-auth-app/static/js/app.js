// Toast System
function showToast(message, type = 'success') {
  let container = document.querySelector('.toast-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'toast-container';
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `
    <span>${message}</span>
  `;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// Auth API Calls
const API_BASE = '/api/auth';

async function register(username, email, password) {
  try {
    const res = await fetch(`${API_BASE}/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password, role: 'student' }),
      credentials: 'same-origin'
    });
    const data = await res.json();
    
    if (res.ok) {
      showToast('Account created successfully!', 'success');
      setTimeout(() => window.location.href = '/login', 1500);
    } else {
      showToast(data.detail || 'Registration failed', 'error');
    }
  } catch (err) {
    showToast('Network error. Please try again.', 'error');
  }
}

async function login(username, password) {
  try {
    const res = await fetch(`${API_BASE}/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
      credentials: 'same-origin'
    });
    const data = await res.json();
    
    if (res.ok) {
      showToast('Logged in successfully!', 'success');
      window.location.href = '/dashboard';
    } else {
      showToast(data.detail || 'Login failed', 'error');
    }
  } catch (err) {
    showToast('Network error. Please try again.', 'error');
  }
}

async function logout() {
  try {
    const res = await fetch(`${API_BASE}/logout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'same-origin'
    });
    if (res.ok) {
      window.location.href = '/';
    }
  } catch (err) {
    showToast('Logout failed', 'error');
  }
}

async function getMe() {
  try {
    const res = await fetch(`${API_BASE}/me`, {
      method: 'GET',
      credentials: 'same-origin'
    });
    if (res.ok) {
      return await res.json();
    }
    return null;
  } catch (err) {
    return null;
  }
}

async function checkAuth() {
  const path = window.location.pathname;
  const isDashboard = path.includes('dashboard');
  const isAuthPage = path.includes('login') || path.includes('register') || path === '/';
  
  const user = await getMe();
  const loader = document.getElementById('global-loader');
  
  if (isDashboard && !user) {
    window.location.href = '/login';
  } else if ((isDashboard || isAuthPage) && user) {
    if (user.role === 'admin') window.location.href = '/admin.html';
    else if (user.role === 'examiner') window.location.href = '/examiner.html';
    else window.location.href = '/student.html';
  } else {
    if (loader) loader.classList.add('hidden');
    if (user) {
      const unameDisplay = document.getElementById('username-display');
      if (unameDisplay) unameDisplay.textContent = user.username;
    }
  }
}

function populateDashboard(user) {
  const dashContent = document.getElementById('dashboard-content');
  if (dashContent) dashContent.classList.remove('hidden');
  
  const unameDisplay = document.getElementById('username-display');
  const initialDisplay = document.getElementById('user-initial');
  const dashUsername = document.getElementById('dash-username');
  const emailDisplay = document.getElementById('email-display');
  const joinDate = document.getElementById('join-date');
  
  if (unameDisplay) unameDisplay.textContent = user.username;
  if (initialDisplay) initialDisplay.textContent = user.username.charAt(0).toUpperCase();
  if (dashUsername) dashUsername.textContent = user.username;
  if (emailDisplay) emailDisplay.textContent = user.email;
  if (joinDate) {
    const date = new Date(user.created_at || Date.now());
    joinDate.textContent = date.toLocaleDateString();
  }
}

// Password Strength
function checkPasswordStrength(password) {
  let strength = 0;
  if (password.length >= 8) strength += 25;
  if (/[A-Z]/.test(password)) strength += 25;
  if (/[a-z]/.test(password)) strength += 25;
  if (/[0-9!@#$%^&*]/.test(password)) strength += 25;
  return strength;
}

// DOM Loaded
document.addEventListener('DOMContentLoaded', () => {
  // Check auth state on page load
  checkAuth();

  // Form handlers
  const loginForm = document.getElementById('login-form');
  if (loginForm) {
    loginForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const u = document.getElementById('login-username').value;
      const p = document.getElementById('login-password').value;
      login(u, p);
    });
  }

  const registerForm = document.getElementById('register-form');
  if (registerForm) {
    const pwInput = document.getElementById('register-password');
    const strengthBar = document.querySelector('.password-strength-bar');
    
    if (pwInput && strengthBar) {
      pwInput.addEventListener('input', (e) => {
        const val = e.target.value;
        const str = checkPasswordStrength(val);
        strengthBar.style.width = `${str}%`;
        
        if (str <= 25) strengthBar.style.backgroundColor = 'var(--error)';
        else if (str <= 75) strengthBar.style.backgroundColor = '#eab308';
        else strengthBar.style.backgroundColor = 'var(--success)';
      });
    }

    registerForm.addEventListener('submit', (e) => {
      e.preventDefault();
      const u = document.getElementById('register-username').value;
      const email = document.getElementById('register-email').value;
      const p = pwInput.value;
      
      if (p.length < 8) {
        showToast('Password must be at least 8 characters', 'error');
        return;
      }
      
      register(u, email, p);
    });
  }

  const logoutBtn = document.getElementById('logout-btn');
  if (logoutBtn) {
    logoutBtn.addEventListener('click', (e) => {
      e.preventDefault();
      logout();
    });
  }
});
