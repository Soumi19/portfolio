'use strict';
(() => {
  const root = new URL('.', document.currentScript.src);
  const $ = (selector, node = document) => node.querySelector(selector);
  if(location.protocol==='file:') {
    for(const link of document.querySelectorAll('a[href]')) {
      const target=new URL(link.href);
      if(target.protocol==='file:' && target.pathname.endsWith('/')) {
        target.pathname+='index.html';
        link.href=target.href;
      }
    }
  }
  const theme = $('.theme'), toggle = $('.toggle'), menu = $('#nav');
  function updateMode() {
    const dark = document.documentElement.dataset.theme === 'dark';
    theme.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
  }
  updateMode();
  theme.onclick = () => {
    const mode = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = mode;
    try {localStorage.setItem('sg-mode', mode);} catch {}
    updateMode();
  };
  const setMenu = open => {
    toggle.setAttribute('aria-expanded', open);
    menu.classList.toggle('open', open);
  };
  toggle.onclick = () => setMenu(!menu.classList.contains('open'));
  document.addEventListener('click', event => {
    if(!event.target.closest('.toggle')) setMenu(false);
  });
  document.addEventListener('keydown', event => {
    if(event.key === 'Escape' && menu.classList.contains('open')) {
      setMenu(false); toggle.focus();
    }
  });
  document.addEventListener('focusin', event => {
    if (!event.target.closest('.top')) setMenu(false);
  });
  window.matchMedia('(min-width:941px)').addEventListener('change', () => setMenu(false));
  for (const img of document.querySelectorAll('img.optional')) {
    img.addEventListener('error', () => {img.hidden = true;});
    if (img.complete && !img.naturalWidth) img.hidden = true;
  }
  if ($('.print')) $('.print').onclick = () => window.print();

  for (const group of document.querySelectorAll('.collection')) {
    const input = $('input', group), select = $('select', group), more = $('.more', group);
    const cards = Array.from(group.querySelectorAll('[data-group]'));
    const batch = Number(group.dataset.limit);
    let max = batch;
    function filter(reset = true) {
      if (reset) max = batch;
      const words = input.value.trim().toLowerCase().split(/\s+/);
      let matched = 0;
      for (const card of cards) {
        const text = [card.textContent, card.dataset.key, card.dataset.group].join(' ').toLowerCase();
        const ok = (!select?.value || select.value === card.dataset.group) && words.every(w => text.includes(w));
        if (ok) matched++;
        card.hidden = !ok || matched > max;
      }
      $('.count', group).textContent = Math.min(matched,max) + ' of ' + matched;
      $('.empty', group).hidden = matched > 0;
      more.hidden = max >= matched;
    }
    more.onclick = () => {
      const next = cards.filter(c => c.hidden);
      max += batch; filter(false);
      const first = next.find(c => !c.hidden);
      if (first) {
        const target = $('a',first) || first;
        if (target === first) target.tabIndex = -1;
        target.focus({preventScroll:true});
        first.scrollIntoView({block:'nearest'});
      }
    };
    $('.reset',group).onclick = () => {
      input.value = ''; if (select) select.value = '';
      filter(); input.focus();
    };
    input.oninput = () => filter();
    if (select) select.onchange = () => filter();
    filter();
  }
  const form = $('.brief');
  if (form) {
    const service = form.elements.service, note = form.elements.message;
    const params = new URLSearchParams(location.search);
    const key = params.get('service');
    const mapping = {writing:'Technical writing',data:'Research & data analytics',web:'Website / web application',crm:'Customised CRM',marketing:'Digital marketing / branding',social:'Digital marketing / branding'};
    const chosen = mapping[key] || key;
    if (Array.from(service.options).some(o => o.value === chosen)) service.value = chosen;
    $('.template').onclick = () => {
      note.value += (note.value ? '\n\n' : '') + 'Goal and audience:\n\nDeliverables:\n\nMaterials available:\n\nDeadline and time zone:\n\nBudget (optional):';
      $('.template').hidden = true; note.focus();
    };
    $('.copy').onclick = async () => {
      try {
        await navigator.clipboard.writeText('contact@soumiganguly.com');
        $('.copy').textContent = 'Email copied';
      } catch { $('.copy').textContent = 'contact@soumiganguly.com'; }
    };
    form.onsubmit = event => {
      event.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      const body = 'Name: '+data.name+'\nEmail: '+data.email+'\n\n'+data.message;
      $('.note',form).textContent = 'Send your draft in your email app. If it didn’t open, email contact@soumiganguly.com directly.';
      location.href = 'mailto:contact@soumiganguly.com?subject='+encodeURIComponent('Portfolio enquiry — '+data.service)+'&body='+encodeURIComponent(body);
    };
  }
  const demo = $('.sales-demo');
  if (demo) {
    const orders = { east: [[100,80000],[120,74400]], west: [[100,80000],[100,84000]] };
    const region = $('select',demo);
    const rupees = value => '₹' + value.toLocaleString('en-IN', {maximumFractionDigits:2});
    const change = (from,to) => {
      const delta = (to/from - 1)*100;
      if (delta === 0) return 'stayed flat';
      return (delta > 0 ? 'rose' : 'fell') + ' by ' + Number(Math.abs(delta).toFixed(1)) + '%';
    };
    const update = () => {
      const values = region.value === 'all'
        ? orders.east.map((row,i)=>row.map((n,j)=>n+orders.west[i][j]))
        : orders[region.value];
      demo.querySelectorAll('tbody tr').forEach((row,i) => {
        const [count,sales] = values[i];
        row.cells[1].textContent = count;
        row.cells[2].textContent = rupees(sales/count);
        row.cells[3].textContent = rupees(sales);
      });
      const [[a,b],[c,d]] = values;
      $('[role=status]',demo).textContent = region.selectedOptions[0].textContent +
        ' · Orders ' + change(a,c) + ' and revenue ' + change(b,d) + '.';
    };
    $('label',demo).hidden = false;
    region.onchange = update;
    update();
  }
  const reader = $('.pdf-reader');
  if (!reader) return;
  const local = path => new URL(path,root).href;
  const status = $('.notice',reader);
  const fail = () => {status.hidden=false;status.textContent='This document could not load. Please reload the page or contact me for an accessible copy.';};
  async function showPDF(){
    if (location.protocol === 'file:') {
      status.textContent = 'Use the hosted site for the page viewer. ';
      const link = document.createElement('a');
      link.href = local(reader.dataset.file);
      link.textContent = 'Open the sample locally';link.className='line-link';status.append(link);
      $('.paper').hidden = $('.pdf-controls').hidden = true;
      return;
    }
    const lib = await import(local('vendor/pdf.mjs'));
    lib.GlobalWorkerOptions.workerSrc = local('vendor/pdf.worker.mjs');
    const pdf = await lib.getDocument({url:local(reader.dataset.file), cMapUrl:local('vendor/cmaps/'), cMapPacked:true, standardFontDataUrl:local('vendor/standard_fonts/'), wasmUrl:local('vendor/wasm/'),isEvalSupported:false}).promise;
    const prev = $('.prev',reader), next = $('.next',reader), input = $('input',reader), paper = $('.paper',reader);
    input.max = pdf.numPages;
    $('.pdf-controls span',reader).textContent = 'of '+pdf.numPages;
    let current=1, revision=0, drawing;
    async function paint(number) {
      const token = ++revision;
      current = Math.max(1, Math.min(pdf.numPages, number));
      input.value = current; input.disabled=false;
      prev.disabled = current === 1; next.disabled = current === pdf.numPages;
      if (drawing) drawing.cancel();
      try {
        const page = await pdf.getPage(current);
        if(token !== revision) return;
        const scale = (paper.clientWidth || 640) / page.getViewport({scale:1}).width;
        const viewport = page.getViewport({scale:scale*Math.min(2,devicePixelRatio || 1)});
        const canvas = document.createElement('canvas');
        canvas.width = viewport.width; canvas.height = viewport.height;
        canvas.setAttribute('role','img');canvas.setAttribute('aria-label','Sample page '+current+' of '+pdf.numPages);
        drawing = page.render({canvasContext:canvas.getContext('2d'),viewport});
        await drawing.promise;
        if (token === revision) {paper.replaceChildren(canvas); status.hidden=true;}
      } catch(error){if(token === revision && error.name !== 'RenderingCancelledException') fail();}
    }
    prev.onclick=()=>paint(current-1);
    next.onclick=()=>paint(current+1);
    input.onchange=()=>paint(Number.isInteger(input.valueAsNumber)?input.valueAsNumber:current);
    let width=paper.clientWidth;
    new ResizeObserver(()=>{if(paper.clientWidth!==width){width=paper.clientWidth;paint(current);}}).observe(paper);
    const start = Number(new URLSearchParams(location.search).get('page'));
    await paint(Number.isSafeInteger(start) && start > 0 && start <= pdf.numPages ? start : 1);
  }
  showPDF().catch(fail);
})();
