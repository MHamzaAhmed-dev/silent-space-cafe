(() => {
  const form = document.getElementById('customer-checkout');
  if (form) {
    const data = JSON.parse(document.getElementById('checkout-data').textContent);
    const kind = form.elements.fulfilment, area = form.elements.delivery_area;
    const labels = {jazzcash: 'JazzCash', easypaisa: 'Easypaisa', card: 'Card (Visa / Mastercard)', cod: 'Cash on delivery', cash: 'Cash at pickup / cafe'};
    const money = value => 'Rs. ' + Number(value).toLocaleString('en-PK', {maximumFractionDigits: 2});
    function update(rebuild) {
      const delivery = kind.value === 'delivery';
      const manual = (data.methods[kind.value] || []).some(method => ['jazzcash', 'easypaisa'].includes(method.code));
      document.getElementById('payment-help').textContent = manual
        ? 'For manual transfers, you will receive your order reference and payment instructions first. The caf\u00e9 verifies each transfer.'
        : 'Choose one of the payment methods shown above.';
      document.querySelectorAll('.delivery-field').forEach(el => {el.hidden = !delivery;});
      const fee = delivery ? data.areas[area.value] : '0';
      document.getElementById('delivery-fee').textContent = fee === undefined ? 'Calculated for your area' : money(fee);
      document.getElementById('checkout-total').textContent = fee === undefined ? 'Select a delivery area' : money(Number(data.subtotal) + Number(fee));
      if (rebuild) {
        const options = document.getElementById('payment-options');
        const selected = options.querySelector('input:checked')?.value;
        options.replaceChildren();
        (data.methods[kind.value] || []).forEach(method => {
          const label = document.createElement('label');label.className = 'payment-option';
          const input = document.createElement('input');input.type = 'radio';input.name = 'payment_method';input.value = method.id;input.setAttribute('form', 'customer-checkout');input.required = true;input.checked = String(method.id) === selected;
          const text = document.createElement('span');text.textContent = labels[method.code];label.append(input, text);options.append(label);
        });
        if (!options.children.length) options.textContent = 'No payment methods available for this option.';
      }
    }
    kind.addEventListener('change', () => update(true));area.addEventListener('change', () => update(false));update(false);
  }
  document.querySelector('[data-copy-receiver]')?.addEventListener('click', async event => {
    const button = event.currentTarget;
    try {await navigator.clipboard.writeText(button.dataset.copyReceiver);button.textContent = 'Copied';}
    catch {button.textContent = 'Select and copy the number above';}
  });

  // Lightweight customer order tracking polling on receipt page.
  const tracker = document.querySelector('[data-order-tracking]');
  if (tracker) {
    const statusUrl = tracker.dataset.statusUrl;
    const statusLabel = document.getElementById('tracking-status-label');
    const paymentLabel = document.getElementById('tracking-payment-label');
    const updatedNote = document.getElementById('tracking-updated');
    const messageEl = document.getElementById('tracking-message');
    const messagesByStatus = {
      out_delivery: 'Your order is on its way.',
      ready_pickup: 'Your order is ready for pickup.',
      preparing: 'We\u2019re preparing your order.',
      completed: 'Your order is completed. Thank you for visiting Silent Space.',
    };
    const activeStep = s => (s === 'ready_pickup' || s === 'out_delivery') ? 'ready' : s;
    let timer = null;
    async function poll() {
      if (document.hidden || tracker.dataset.currentStatus === 'completed') return;
      try {
        const resp = await fetch(statusUrl, {credentials: 'same-origin'});
        if (!resp.ok) return;
        const data = await resp.json();
        tracker.dataset.currentStatus = data.status;
        if (statusLabel) statusLabel.textContent = data.status_display;
        if (paymentLabel) paymentLabel.textContent = data.payment_status_display;
        if (messageEl && messagesByStatus[data.status]) messageEl.textContent = messagesByStatus[data.status];
        tracker.querySelectorAll('[data-step]').forEach(el => {
          const isCurrent = el.dataset.step === activeStep(data.status);
          el.style.fontWeight = isCurrent ? '700' : '400';
          el.style.opacity = isCurrent ? '1' : '0.65';
        });
        if (updatedNote) {
          updatedNote.textContent = `Status checked at ${new Date().toLocaleTimeString([], {hour: '2-digit', minute: '2-digit', second: '2-digit'})}`;
        }
        if (data.status === 'completed' && timer) {
          clearInterval(timer);
          timer = null;
        }
      } catch {
        // Silent retry on next interval
      }
    }
    if (tracker.dataset.currentStatus !== 'completed') {
      timer = setInterval(poll, 8000);
    }
  }
})();
