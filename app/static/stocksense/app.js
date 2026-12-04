'use strict';
// Adapted from Umut's UI: reuse the DOM builder, auth card and CSS.
// Authentication is handled exclusively by the existing Flask API.
const root = document.getElementById('app');
let user = null;

function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else if (k === 'class') el.className = v;
    else if (v !== false && v != null) el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat()) {
    if (kid != null && kid !== false) {
      el.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
  }
  return el;
}

async function api(method, url, body) {
  const options = { method, credentials: 'same-origin', headers: { Accept: 'application/json' } };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  const res = await fetch(url, options);
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const error = new Error(data?.error || `Request failed (${res.status}).`);
    error.status = res.status;
    throw error;
  }
  if (data === null) throw new Error('Unexpected response from the backend.');
  return data;
}

function loginView(message = '') {
  const error = h('div', { class: 'msg error', role: 'alert', hidden: !message }, message);
  const email = h('input', { id: 'email', name: 'email', type: 'email', required: true, autocomplete: 'username' });
  const password = h('input', { id: 'password', name: 'password', type: 'password', required: true, autocomplete: 'current-password' });
  const submit = h('button', { class: 'btn primary block', type: 'submit' }, 'Log in');
  const form = h('form', { onsubmit: async (event) => {
    event.preventDefault();
    error.hidden = true;
    submit.disabled = true;
    try {
      const data = await api('POST', '/login', { email: email.value, password: password.value });
      user = data.user;
      if (!user || !['admin', 'staff'].includes(user.role)) throw new Error('Unexpected user response.');
      render();
    } catch (e) {
      user = null;
      error.textContent = e.message;
      error.hidden = false;
    } finally {
      submit.disabled = false;
    }
  } }, h('label', { for: 'email' }, 'E-mail'), email, h('label', { for: 'password' }, 'Password'), password,
    h('div', { style: 'margin-top:16px' }, submit));
  const card = h('div', { class: 'card auth' }, h('div', { class: 'logo' }, 'S'),
    h('h1', {}, 'StockSense'), h('p', { class: 'muted' }, 'Inventory and order tracking for small businesses'),
    h('p', { class: 'muted' }, 'Frontend integration preview'), error, form);
  return h('div', { class: 'auth-wrap' }, card);
}

function render(message = '') {
  root.replaceChildren();
  if (!user) {
    root.append(loginView(message));
    return;
  }
  const error = h('div', { class: 'msg error', role: 'alert', hidden: true });
  const button = h('button', { class: 'btn', onclick: async () => {
    button.disabled = true;
    try {
      await api('POST', '/logout');
      user = null;
      render();
    } catch (e) {
      if (e.status === 401) {
        user = null;
        render('Session expired. Please log in again.');
      } else {
        error.textContent = e.message;
        error.hidden = false;
      }
    } finally {
      button.disabled = false;
    }
  } }, 'Log out');
  root.append(h('header', { class: 'top' }, h('span', { class: 'brand' }, 'StockSense'),
    h('nav', {}), h('span', { class: 'who' }, `${user.name} (${user.role})`), button),
    h('main', {}, h('div', { class: 'card' }, h('h1', {}, 'Authentication connected'),
      h('p', {}, `Signed in as ${user.name}.`), h('p', {}, `Role: ${user.role}`),
      h('p', { class: 'muted' }, 'The inventory screens will be integrated in subsequent milestones.'), error)));
}

async function start() {
  root.replaceChildren(h('main', {}, 'Checking session...'));
  try {
    user = await api('GET', '/me');
    if (!user || !['admin', 'staff'].includes(user.role)) throw new Error('Unexpected user response.');
    render();
  } catch (e) {
    user = null;
    render(e.status === 401 ? '' : e.message);
  }
}

start();
