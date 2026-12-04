'use strict';
// Adapted from Umut's UI: reuse the DOM builder, auth card and CSS.
// Authentication is handled exclusively by the existing Flask API.
const root = document.getElementById('app');
let user = null;
let view = 'dashboard';
let generation = 0;
const routed = root.dataset.routed === 'true';
const pagePaths = {dashboard:'/ui/dashboard',products:'/ui/products',stock:'/ui/stock',alerts:'/ui/alerts',catalog:'/ui/suppliers',orders:'/ui/orders',report:'/ui/report'};
function navigate(id) { if(routed) location.assign(pagePaths[id]); else {view=id;render();} }
const displayDate = value => value ? String(value).replace('T',' ').split('.')[0] : '—';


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
      if (routed) { location.assign('/ui/dashboard'); return; }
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
    h('p', { class: 'muted' }, 'Inventory management system'), error, form);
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

async function productsView(role, current) {
  const [categories, suppliers] = await Promise.all([getList('/categories'), getList('/suppliers')]);
  const admin = role === 'admin';
  const search = h('input', {type:'search', placeholder:'Search name or SKU', 'aria-label':'Search products'});
  const message = h('div', {role:'status', hidden:true});
  const tableArea = h('div', {class:'card', style:'overflow-x:auto'});
  const editor = h('div', {class:'card', hidden:true});
  let requestId = 0;
  function notify(text, bad=false) { message.className = bad?'msg error':'msg'; message.textContent=text; message.hidden=false; }
  const labelFor = (list,id) => list.find(x=>x.id===id)?.name || String(id);
  async function refresh() {
    const id = ++requestId;
    tableArea.replaceChildren(h('p',{role:'status'},'Loading products...'));
    try {
      const products = await getList('/products?search='+encodeURIComponent(search.value.trim()));
      if (!current() || id!==requestId) return;
      const headings=['SKU','Product','Category','Supplier','Unit price','Quantity','Reorder level','Status'];
      if(admin) headings.push('Actions');
      const rows=products.map(p=>h('tr',{},
        h('td',{},p.sku),h('td',{},p.name),h('td',{},labelFor(categories,p.category_id)),
        h('td',{},labelFor(suppliers,p.supplier_id)),h('td',{},Number(p.unit_price).toFixed(2)),
        h('td',{},p.quantity),h('td',{},p.reorder_level),
        h('td',{},h('span',{class:p.low_stock?'badge bad':'badge'},p.quantity===0?'Out of stock':p.low_stock?'Low stock':'In stock')),
        admin?h('td',{},h('button',{class:'btn',onclick:()=>openEditor(p)},'Edit'),' ',h('button',{class:'btn',onclick:async e=>{
          if(!confirm(`Delete ${p.name}?`))return;
          e.currentTarget.disabled=true;
          try{await api('DELETE','/products/'+p.id);if(current()){notify('Product deleted.');await refresh();}}
          catch(err){handleError(err);} finally{if(current()) e.target.disabled=false;}
        }},'Delete')):null));
      tableArea.replaceChildren(h('p',{class:'muted'},`${products.length} products`), products.length?h('table',{},h('thead',{},h('tr',{},headings.map(x=>h('th',{scope:'col'},x)))),h('tbody',{},rows)):h('p',{},'No matching products.'));
    }catch(err){if(current()&&id===requestId){tableArea.replaceChildren(h('p',{},'Unable to load products.'));handleError(err);}}
  }
  function handleError(err){if(!current())return;if(err.status===401){user=null;view='dashboard';render('Session expired. Please log in again.');}else notify(err.message,true);}
  function openEditor(p=null){
    if(!admin)return;
    const field=(name,type,value,extra={})=>h('input',{name,type,value,required:true,...extra});
    const select=(name,list,value)=>{const el=h('select',{name,required:true},h('option',{value:''},'Select...'),list.map(x=>h('option',{value:x.id},x.name)));el.value=value??'';return el;};
    const name=field('name','text',p?.name??'');const sku=field('sku','text',p?.sku??'');
    const category=select('category_id',categories,p?.category_id);const supplier=select('supplier_id',suppliers,p?.supplier_id);
    const price=field('unit_price','number',p?.unit_price??'',{min:0,max:99999999.99,step:'0.01'});
    const quantity=field('quantity','number',p?.quantity??0,{min:0,step:1,disabled:!!p});
    const reorder=field('reorder_level','number',p?.reorder_level??0,{min:0,step:1});
    const submit=h('button',{type:'submit',class:'btn primary'},'Save product');
    const localError=h('div',{class:'msg error',role:'alert',hidden:true});
    const wrap=(label,input)=>h('label',{style:'display:block;margin:8px 0'},label,input);
    const form=h('form',{onsubmit:async e=>{e.preventDefault();submit.disabled=true;localError.hidden=true;
      const body={name:name.value.trim(),sku:sku.value.trim(),category_id:Number(category.value),supplier_id:Number(supplier.value),unit_price:Number(price.value),reorder_level:Number(reorder.value)};
      if(!p)body.quantity=Number(quantity.value);
      try{await api(p?'PUT':'POST',p?'/products/'+p.id:'/products',body);if(current()){editor.hidden=true;notify(p?'Product updated.':'Product created.');await refresh();}}
      catch(err){if(err.status===401)handleError(err);else{localError.textContent=err.message;localError.hidden=false;}}
      finally{submit.disabled=false;}
    }},wrap('Product name',name),wrap('SKU',sku),wrap('Category',category),wrap('Supplier',supplier),wrap('Unit price',price),wrap(p?'Quantity (use stock operations to change)':'Initial quantity',quantity),wrap('Reorder level',reorder),localError,submit,' ',h('button',{class:'btn',type:'button',onclick:()=>{editor.hidden=true;}},'Cancel'));
    editor.replaceChildren(h('h2',{},p?'Edit product':'Add product'),form);editor.hidden=false;editor.scrollIntoView({block:'nearest'});
  }
  const searchForm=h('form',{class:'row',onsubmit:e=>{e.preventDefault();refresh();}},search,h('button',{class:'btn',type:'submit'},'Search'),h('button',{class:'btn',type:'button',onclick:()=>{search.value='';refresh();}},'Clear'));
  const result=h('div',{},h('div',{class:'row between'},h('h1',{},'Products'),admin?h('button',{class:'btn primary',onclick:()=>openEditor()},'Add product'):null),h('p',{class:'muted'},admin?'Manage inventory products.':'View and search inventory products.'),searchForm,message,editor,tableArea);
  await refresh();return result;
}

async function stockView(current) {
  const products = await getList('/products');
  const product = h('select', {required:true, id:'stock-product'}, h('option',{value:''},'Select a product'), products.map(p=>h('option',{value:p.id},`${p.sku} — ${p.name}`)));
  const kind = h('select',{id:'stock-kind',required:true}, h('option',{value:'out'},'Sale (stock out)'),h('option',{value:'in'},'Delivery (stock in)'));
  const quantity = h('input',{id:'stock-quantity',type:'number',min:1,step:1,required:true});
  const info = h('p',{class:'muted',role:'status'},'Select a product to view its current stock.');
  const message = h('div',{role:'status',hidden:true});
  const submit = h('button',{class:'btn primary',type:'submit',disabled:!products.length},'Record movement');
  function showStock(){
    const p=products.find(x=>String(x.id)===product.value);
    info.textContent=p?`Current quantity: ${p.quantity} | Reorder level: ${p.reorder_level} | ${p.quantity===0?'Out of stock':p.low_stock?'Low stock':'In stock'}`:'Select a product to view its current stock.';
  }
  product.addEventListener('change',showStock);
  function notify(text,bad=false){message.className=bad?'msg error':'msg';message.textContent=text;message.hidden=false;}
  const form=h('form',{onsubmit:async e=>{
    e.preventDefault();
    const p=products.find(x=>String(x.id)===product.value);
    const amount=Number(quantity.value);
    if(!p||!Number.isSafeInteger(amount)||amount<1){notify('Select a product and enter a positive whole number.',true);return;}
    const direction=kind.value;
    if(!['in','out'].includes(direction))return;
    submit.disabled=true;product.disabled=true;kind.disabled=true;quantity.disabled=true;message.hidden=true;
    try{
      const result=await api('POST','/stock/'+direction,{product_id:p.id,quantity:amount});
      if(!current())return;
      p.quantity=result.new_quantity;p.low_stock=result.low_stock;
      showStock();quantity.value='';
      notify(`${direction==='in'?'Delivery':'Sale'} recorded. New quantity: ${result.new_quantity}. ${result.low_stock?'Low-stock warning: product is at or below its reorder level.':'Product is above its reorder level.'}`);
    }catch(err){
      if(!current())return;
      if(err.status===401){user=null;view='dashboard';render('Session expired. Please log in again.');}
      else notify(err.message,true);
    }finally{submit.disabled=false;product.disabled=false;kind.disabled=false;quantity.disabled=false;}
  }},h('label',{for:'stock-product'},'Product'),product,info,h('label',{for:'stock-kind'},'Movement type'),kind,h('label',{for:'stock-quantity'},'Quantity'),quantity,h('div',{style:'margin-top:16px'},submit));
  return h('div',{},h('div',{class:'row between'},h('h1',{},'Stock management'),h('button',{class:'btn',onclick:()=>render()},'Refresh')),h('p',{class:'muted'},'Record sales and deliveries. Stock quantities and alerts are updated by the Flask backend.'),message,h('div',{class:'card'},products.length?form:h('p',{},'No products available.')));
}

async function catalogView(role, current) {
  const admin = role === 'admin';
  const message = h('div',{role:'status',hidden:true});
  const lists = h('div',{});
  function notify(text,bad=false){if(!current())return;message.className=bad?'msg error':'msg';message.textContent=text;message.hidden=false;}
  function fail(err){if(!current())return;if(err.status===401){user=null;view='dashboard';render('Session expired. Please log in again.');}else notify(err.message,true);}
  function table(headings,rows){return rows.length?h('table',{},h('thead',{},h('tr',{},headings.map(x=>h('th',{scope:'col'},x)))),h('tbody',{},rows.map(row=>h('tr',{},row.map(x=>h('td',{},x??'—')))))):h('p',{},'No records available.');}
  function deleteButton(record, supplier){
    const label = supplier ? 'supplier' : 'category';
    const button = h('button', {class:'btn', type:'button', style:'color:#ff8787'}, 'Delete');
    button.addEventListener('click', async () => {
      if (!admin || !current() || !confirm(`Delete ${label} "${record.name}"?`)) return;
      button.disabled = true;
      message.hidden = true;
      try {
        await api('DELETE', (supplier ? '/suppliers/' : '/categories/') + record.id);
        if (!current()) return;
        notify(supplier ? 'Supplier deleted successfully.' : 'Category deleted successfully.');
        await refresh();
      } catch (err) { fail(err); }
      finally { button.disabled = false; }
    });
    return button;
  }
  async function refresh(){
    const [categories,suppliers]=await Promise.all([getList('/categories'),getList('/suppliers')]);
    if(!current())return;
    const supplierHeadings=['ID','Supplier','Email','Phone'];
    const categoryHeadings=['ID','Category'];
    if(admin){supplierHeadings.push('Actions');categoryHeadings.push('Actions');}
    const supplierRows=suppliers.map(s=>[s.id,s.name,s.email||'—',s.phone||'—',...(admin?[deleteButton(s,true)]:[])]);
    const categoryRows=categories.map(c=>[c.id,c.name,...(admin?[deleteButton(c,false)]:[])]);
    lists.replaceChildren(
      h('h2',{},'Suppliers'),h('div',{class:'card',style:'overflow-x:auto'},h('p',{class:'muted'},`${suppliers.length} suppliers`),table(supplierHeadings,supplierRows)),
      h('h2',{},'Categories'),h('div',{class:'card',style:'overflow-x:auto'},h('p',{class:'muted'},`${categories.length} categories`),table(categoryHeadings,categoryRows)));
  }
  function createForm(supplier){
    const name=h('input',{required:true,type:'text',maxlength:100,style:'width:100%;box-sizing:border-box'});
    const email=h('input',{type:'email',maxlength:120,style:'width:100%;box-sizing:border-box'});
    const phone=h('input',{type:'tel',maxlength:30,style:'width:100%;box-sizing:border-box'});
    const submit=h('button',{class:'btn primary',type:'submit'},supplier?'Add supplier':'Add category');
    const wrap=(label,input)=>h('label',{style:'display:block;margin:8px 0'},label,input);
    const form=h('form',{onsubmit:async e=>{
      e.preventDefault();message.hidden=true;
      const body={name:name.value.trim()};
      if(!body.name){notify('Name is required.',true);return;}
      if(supplier){body.email=email.value.trim()||null;body.phone=phone.value.trim()||null;}
      submit.disabled=true;
      try{await api('POST',supplier?'/suppliers':'/categories',body);if(!current())return;form.reset();notify(supplier?'Supplier created.':'Category created.');await refresh();}
      catch(err){fail(err);}finally{submit.disabled=false;}
    }},wrap(supplier?'Supplier name':'Category name',name),supplier?wrap('Email (optional)',email):null,supplier?wrap('Phone (optional)',phone):null,h('div',{style:'margin-top:16px'},submit));
    return h('div',{class:'card'},h('h2',{},supplier?'New supplier':'New category'),form);
  }
  const result=h('div',{},h('div',{class:'row between'},h('h1',{},'Suppliers and categories'),h('button',{class:'btn',onclick:()=>render()},'Refresh')),h('p',{class:'muted'},admin?'Manage suppliers and product categories.':'View suppliers and product categories.'),message,admin?h('div',{style:'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%, 320px),1fr));gap:16px;align-items:start'},createForm(true),createForm(false)):null,lists);
  await refresh();return result;
}

async function ordersView(role, current) {
  if (role !== 'admin') return h('p', {}, 'Administrator permission required.');
  const [suppliers, products] = await Promise.all([getList('/suppliers'), getList('/products')]);
  const message = h('div', {role:'status', hidden:true});
  const list = h('div', {class:'card', style:'overflow-x:auto'});
  const detail = h('div', {class:'card', hidden:true});
  const editor = h('div', {class:'card', hidden:true});
  let busy = false, selected = null, orders = [];
  const money = n => Number(n).toFixed(2);
  const supplierName = id => suppliers.find(s=>s.id===id)?.name || `Supplier #${id}`;
  const productName = id => products.find(p=>p.id===id)?.name || `Product #${id}`;
  const table = (headings,rows) => h('table', {}, h('thead', {}, h('tr', {}, headings.map(x=>h('th',{scope:'col'},x)))), h('tbody',{},rows.map(r=>h('tr',{},r.map(x=>h('td',{},x))))));
  function notify(text,bad=false){if(current()){message.className=bad?'msg error':'msg';message.textContent=text;message.hidden=false;}}
  function fail(err){if(!current())return;if(err.status===401){user=null;view='dashboard';render('Session expired. Please log in again.');}else notify(err.message,true);}
  function action(label,fn,style=''){return h('button',{class:'btn',type:'button',style,onclick:fn},label);}
  async function transition(order, verb){
    if(busy||!current())return;
    if(!confirm(`${verb} order #${order.id}?${verb==='Receive'?' This will increase inventory quantities.':''}`))return;
    busy=true;message.hidden=true;
    try{
      const updated=verb==='Receive'?await api('POST',`/orders/${order.id}/receive`):await api('PUT',`/orders/${order.id}/status`,{status:verb==='Send'?'Sent':'Cancelled'});
      if(!current())return;
      selected=updated.id;
      notify(`Order #${updated.id} is now ${updated.status}.${updated.status==='Received'?' Inventory replenished.':''}`);
      await refresh();
    }catch(err){fail(err);}finally{busy=false;}
  }
  function controls(o){return h('div',{style:'display:flex;gap:6px;flex-wrap:wrap'},action('View',()=>{if(!busy){if(routed){location.assign('/ui/orders/'+o.id);return;}selected=o.id;showDetail(o);detail.scrollIntoView({block:'nearest'});}}),o.status==='Draft'?action('Send',()=>transition(o,'Send')):null,o.status==='Sent'?action('Receive',()=>transition(o,'Receive')):null,['Draft','Sent'].includes(o.status)?action('Cancel order',()=>transition(o,'Cancel'),'color:#ff8787'):null);}
  function showDetail(o){
    detail.hidden=false;
    detail.replaceChildren(h('div',{class:'row between'},h('h2',{},`Order #${o.id}`),action('Close',()=>{if(routed){navigate('orders');return;}selected=null;detail.hidden=true;})),h('p',{},`Supplier: ${supplierName(o.supplier_id)} | Status: ${o.status}`),h('p',{class:'muted'},`Created: ${displayDate(o.created_at)} | Received: ${displayDate(o.received_at)}`),table(['Product','Quantity','Unit cost','Subtotal'],o.items.map(i=>[productName(i.product_id),i.quantity,money(i.unit_cost),money(i.subtotal)])),h('p',{},`Total: ${money(o.total)}`));
  }
  async function refresh(){
    orders=await getList('/orders');if(!current())return;
    list.replaceChildren(h('p',{class:'muted'},`${orders.length} purchase orders`),orders.length?table(['ID','Supplier','Status','Items','Total','Created','Actions'],orders.map(o=>[o.id,supplierName(o.supplier_id),h('span',{class:o.status==='Cancelled'?'badge bad':'badge'},o.status),o.items.length,money(o.total),displayDate(o.created_at),controls(o)])):h('p',{},'No purchase orders yet.'));
    const order=orders.find(o=>o.id===selected);if(order)showDetail(order);else detail.hidden=true;
  }
  function openEditor(){
    if(busy)return;
    const supplier=h('select',{required:true,style:'width:100%'},h('option',{value:''},'Select supplier'),suppliers.map(s=>h('option',{value:s.id},s.name)));
    const items=h('div',{}), total=h('p',{},'Estimated total: 0.00');
    const rows=[];
    const submit=h('button',{class:'btn primary',type:'submit'},'Create draft order');
    const add=action('Add item',()=>addRow());
    function recalc(){total.textContent='Estimated total: '+money(rows.reduce((sum,r)=>sum+(Number(r.qty.value)||0)*(Number(r.cost.value)||0),0));}
    function addRow(){
      if(busy)return;
      const available=products.filter(p=>String(p.supplier_id)===supplier.value);
      if(!available.length){notify('Select a supplier with products first.',true);return;}
      const product=h('select',{required:true,style:'width:100%'},h('option',{value:''},'Select product'),available.map(p=>h('option',{value:p.id},`${p.sku} — ${p.name}`)));
      const qty=h('input',{type:'number',min:1,step:1,required:true,value:1,style:'width:100%'});
      const cost=h('input',{type:'number',min:0,max:99999999.99,step:'0.01',required:true,style:'width:100%'});
      const row={product,qty,cost};
      const wrap=(label,input)=>h('label',{style:'display:block;min-width:0'},label,input);
      row.el=h('div',{style:'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));gap:10px;align-items:end;margin:12px 0'},wrap('Product',product),wrap('Quantity',qty),wrap('Unit cost',cost),action('Remove',()=>{if(busy)return;rows.splice(rows.indexOf(row),1);row.el.remove();recalc();}));
      qty.addEventListener('input',recalc);cost.addEventListener('input',recalc);
      rows.push(row);items.append(row.el);recalc();
    }
    supplier.addEventListener('change',()=>{rows.length=0;items.replaceChildren();message.hidden=true;addRow();recalc();});
    const form=h('form',{onsubmit:async e=>{
      e.preventDefault();if(busy||!current())return;message.hidden=true;
      const data=rows.map(r=>({product_id:Number(r.product.value),quantity:Number(r.qty.value),unit_cost:Number(r.cost.value)}));
      if(!supplier.value||!data.length||data.some((x,i)=>!x.product_id||!Number.isSafeInteger(x.quantity)||x.quantity<1||rows[i].cost.value===''||!Number.isFinite(x.unit_cost)||x.unit_cost<0||x.unit_cost>99999999.99)){notify('Select a supplier and enter valid order items.',true);return;}
      if(new Set(data.map(x=>x.product_id)).size!==data.length){notify('Duplicate product in order.',true);return;}
      busy=true;const fields=Array.from(form.querySelectorAll('input,select,button'));fields.forEach(el=>el.disabled=true);
      try{const order=await api('POST','/orders',{supplier_id:Number(supplier.value),items:data});if(!current())return;editor.hidden=true;selected=order.id;notify(`Order #${order.id} created as Draft.`);await refresh();}catch(err){fail(err);}finally{busy=false;fields.forEach(el=>el.disabled=false);}
    }},h('label',{},'Supplier',supplier),h('p',{class:'muted'},'Choose the supplier, then add products and enter purchase costs.'),items,add,total,submit,' ',action('Close form',()=>{if(!busy){if(routed && root.dataset.newOrder==='true')navigate('orders');else editor.hidden=true;}}));
    editor.replaceChildren(h('h2',{},'New purchase order'),form);editor.hidden=false;editor.scrollIntoView({block:'nearest'});
  }
  const result=h('div',{},h('div',{class:'row between'},h('h1',{},'Purchase orders'),h('div',{class:'row'},action('Refresh',()=>{if(!busy)render();}),h('button',{class:'btn primary',type:'button',onclick:()=>routed?location.assign('/ui/orders/new'):openEditor()},'New order'))),h('p',{class:'muted'},'Create draft orders, mark them sent, receive deliveries or cancel orders. Stock changes only when received.'),message,editor,list,detail);
  if(routed && root.dataset.orderId) selected=Number(root.dataset.orderId);
  await refresh();
  if(routed && root.dataset.newOrder==='true') openEditor();
  return result;
}

async function reportView(role) {
  if (role !== 'admin') return h('p', {}, 'Administrator permission required.');
  const report = await api('GET', '/reports/stock');
  const money = n => Number(n).toFixed(2);
  const date = s => s ? String(s).replace('T', ' ').split('.')[0] : '—';
  const products = report.products;
  const productName = id => products.find(p => p.id === id)?.name || `Product #${id}`;
  const table = (headings, rows) => h('div', {class:'card',style:'overflow-x:auto'},
    rows.length ? h('table', {}, h('thead', {}, h('tr', {}, headings.map(x => h('th',{scope:'col'},x)))),
      h('tbody', {}, rows.map(r => h('tr', {}, r.map(x => h('td', {}, x)))))) : h('p', {}, 'No records available.'));
  const cards = [stat(report.total_products,'Products'),stat(report.total_units,'Total units'),
    stat(money(report.inventory_value),'Inventory value'),stat(report.low_stock_count,'Low stock (includes out of stock)',report.low_stock_count?'bad':''),
    stat(report.out_of_stock_count,'Out of stock',report.out_of_stock_count?'bad':''),stat(report.total_movements,'Stock movements'),
    stat(report.total_stock_in,'Units received (IN)'),stat(report.total_stock_out,'Units removed (OUT)'),stat(report.total_orders,'Purchase orders')];
  const gridStyle = 'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,180px),1fr));gap:12px';
  const movementFilter = h('select', {'aria-label':'Filter stock movements'}, h('option',{value:''},'All movements'),h('option',{value:'IN'},'Stock in'),h('option',{value:'OUT'},'Stock out'));
  const movementArea = h('div',{});
  function showMovements(){
    const rows = report.movements.filter(m=>!movementFilter.value||m.type===movementFilter.value);
    movementArea.replaceChildren(h('p',{class:'muted'},`${rows.length} stock movements`),table(['ID','Product','Type','Quantity','User ID','Created'],rows.map(m=>[m.id,productName(m.product_id),h('span',{class:m.type==='OUT'?'badge bad':'badge'},m.type),m.quantity,m.user_id,date(m.created_at)])));
  }
  movementFilter.addEventListener('change',showMovements);showMovements();
  return h('div',{},h('div',{class:'row between'},h('h1',{},'Stock report'),h('button',{class:'btn',onclick:()=>render()},'Refresh')),
    h('p',{class:'muted'},'Inventory valuation, stock movements and purchase order history. Read-only report from the Flask backend.'),
    h('div',{style:gridStyle},cards),h('p',{class:'muted'},'Inventory value = current quantity × product unit price. Stock movement totals reflect recorded transactions, not opening stock.'),
    h('h2',{},'Orders by status'),h('div',{style:gridStyle},['Draft','Sent','Received','Cancelled'].map(s=>stat(report.order_summary[s],s))),
    h('h2',{},'Low-stock products'),alertsCard(report.low_stock_products),
    h('h2',{},'Inventory valuation'),table(['SKU','Product','Quantity','Unit price','Stock value'],products.map(p=>[p.sku,p.name,p.quantity,money(p.unit_price),money(p.quantity*p.unit_price)])),
    h('div',{class:'row between'},h('h2',{},'Stock movement history'),movementFilter),movementArea,
    h('h2',{},'Purchase order history'),table(['ID','Supplier ID','Status','Items','Total','Created','Received'],report.orders.map(o=>[o.id,o.supplier_id,o.status,o.items.length,money(o.total),date(o.created_at),date(o.received_at)])));
}

async function loadView(main, activeView, role, ticket) {
  const current = () => ticket === generation;
  const refresh = () => render();
  try {
    let content;
    if (activeView === 'products') {
      content = await productsView(role, current);
    } else if (activeView === 'stock') {
      content = await stockView(current);
    } else if (activeView === 'report') {
      content = await reportView(role);
    } else if (activeView === 'orders') {
      content = await ordersView(role, current);
    } else if (activeView === 'catalog') {
      content = await catalogView(role, current);
    } else if (activeView === 'alerts') {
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
          h('button', { class: 'btn', onclick: () => navigate('alerts') }, 'View alerts')),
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
    if(routed && location.pathname !== '/ui/login'){location.replace('/ui/login');return;}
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
    [['dashboard', 'Dashboard'], ['products', 'Products'], ['stock', 'Stock'], ['alerts', 'Alerts'], ['catalog', 'Suppliers'], ...(user.role === 'admin' ? [['orders', 'Orders'], ['report', 'Reports']] : [])].map(([id, label]) =>
      h('button', { type: 'button', class: view === id ? 'active' : '',
        'aria-current': view === id ? 'page' : null,
        onclick: () => navigate(id) }, label)));
  const main = h('main', {class:'container-fluid'}, h('p', { role: 'status' }, 'Loading inventory...'));
  root.append(h('header', { class: 'top' }, h('span', { class: 'brand' }, 'StockSense'),
    nav, h('span', { class: 'who' }, `${user.name} (${user.role})`), button), error, main);
  loadView(main, view, user.role, ticket);
}

async function start() {
  root.replaceChildren(h('main', {}, 'Checking session...'));
  try {
    user = await api('GET', '/me');
    if (!user || !['admin', 'staff'].includes(user.role)) throw new Error('Unexpected user response.');
    if(routed){view=root.dataset.view || 'dashboard'; if(location.pathname==='/ui/login'){location.replace('/ui/dashboard');return;}}
    render();
  } catch (e) {
    user = null;
    render(e.status === 401 ? '' : e.message);
  }
}

start();
