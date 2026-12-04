'use strict';
// Adapted from Umut's UI: reuse the DOM builder, auth card and CSS.
// Authentication is handled exclusively by the existing Flask API.
const root = document.getElementById('app');
let user = null;
let view = 'dashboard';
let generation = 0;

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
      view = 'dashboard';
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

// Dashboard and alerts use only read-only Flask API requests.
function stat(value, label, tone = '') {
  return h('div', { class: `stat ${tone}` }, h('b', {}, value), label);
}

function alertsCard(products) {
  if (!products.length) {
    return h('div', { class: 'card' }, h('p', {}, 'All products are above their reorder level.'));
  }
  const headings = ['SKU', 'Product', 'Quantity', 'Reorder level', 'Status'];
  return h('div', { class: 'card' }, h('table', {},
    h('thead', {}, h('tr', {}, headings.map(label => h('th', { scope: 'col' }, label)))),
    h('tbody', {}, products.map(p => h('tr', {},
      h('td', {}, p.sku), h('td', {}, p.name),
      h('td', { class: 'num' }, p.quantity),
      h('td', { class: 'num' }, p.reorder_level),
      h('td', {}, h('span', { class: 'badge bad' }, p.quantity === 0 ? 'Out of stock' : 'Low stock')))))));
}

async function getList(url) {
  const data = await api('GET', url);
  if (!Array.isArray(data)) throw new Error(`Unexpected list response from ${url}.`);
  return data;
}

async function loadView(main, activeView, role, ticket) {
  const current = () => ticket === generation;
  const refresh = () => render();
  try {
    let content;
    if (activeView === 'alerts') {
      const alerts = await getList('/alerts/low-stock');
      content = h('div', {},
        h('div', { class: 'row between' }, h('h1', {}, 'Low-stock alerts'),
          h('button', { class: 'btn', onclick: refresh }, 'Refresh')),
        h('p', { class: 'muted' }, `${alerts.length} products at or below their reorder level.`),
        alertsCard(alerts));
    } else {
      const requests = [getList('/products'), getList('/alerts/low-stock')];
      if (role === 'admin') requests.push(getList('/orders'));
      const [products, alerts, orders] = await Promise.all(requests);
      const out = products.filter(p => p.quantity === 0).length;
      const units = products.reduce((sum, p) => sum + Number(p.quantity), 0);
      const cards = [stat(products.length, 'Products'), stat(alerts.length, 'Low stock (includes out of stock)', alerts.length ? 'bad' : ''),
        stat(out, 'Out of stock', out ? 'bad' : ''), stat(units, 'Total units')];
      if (role === 'admin') {
        cards.push(stat(orders.filter(o => ['Draft', 'Sent'].includes(o.status)).length, 'Open purchase orders'));
      }
      const orderSummary = role === 'admin' ? h('section', {}, h('h2', {}, 'Orders by status'),
        h('div', { class: 'grid' }, ['Draft', 'Sent', 'Received', 'Cancelled'].map(status =>
          stat(orders.filter(o => o.status === status).length, status)))) : null;
      content = h('div', {},
        h('div', { class: 'row between' }, h('h1', {}, 'Dashboard'), h('button', { class: 'btn', onclick: refresh }, 'Refresh')),
        h('p', { class: 'muted' }, `Welcome, ${user ? user.name : ''}. Inventory overview from the live database.`),
        h('div', { class: 'grid' }, cards), orderSummary,
        h('div', { class: 'row between' }, h('h2', {}, 'Needs attention'),
          h('button', { class: 'btn', onclick: () => { view = 'alerts'; render(); } }, 'View alerts')),
        alertsCard(alerts));
    }
    if (current()) main.replaceChildren(content);
  } catch (e) {
    if (!current()) return;
    if (e.status === 401) {
      user = null;
      view = 'dashboard';
      render('Session expired. Please log in again.');
    } else {
      main.replaceChildren(h('div', { class: 'msg error', role: 'alert' }, e.message),
        h('button', { class: 'btn', onclick: refresh }, 'Try again'));
    }
  }
}

function render(message = '') {
  const ticket = ++generation;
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
      view = 'dashboard';
      render();
    } catch (e) {
      if (e.status === 401) {
        user = null;
        view = 'dashboard';
        render('Session expired. Please log in again.');
      } else {
        error.textContent = e.message;
        error.hidden = false;
      }
    } finally {
      button.disabled = false;
    }
  } }, 'Log out');
  const nav = h('nav', { 'aria-label': 'Main navigation' },
    [['dashboard', 'Dashboard'], ['alerts', 'Alerts']].map(([id, label]) =>
      h('button', { type: 'button', class: view === id ? 'active' : '',
        'aria-current': view === id ? 'page' : null,
        onclick: () => { view = id; render(); } }, label)));
  const main = h('main', {}, h('p', { role: 'status' }, 'Loading inventory...'));
  root.append(h('header', { class: 'top' }, h('span', { class: 'brand' }, 'StockSense'),
    nav, h('span', { class: 'who' }, `${user.name} (${user.role})`), button), error, main);
  loadView(main, view, user.role, ticket);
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
