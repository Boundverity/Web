(function () {
  'use strict';
  document.documentElement.classList.add('js');
  var button = document.querySelector('.menu-btn');
  var nav = document.getElementById('main-nav');
  if (button && nav) {
    function menu(open) {
      nav.classList.toggle('open', open);
      button.setAttribute('aria-expanded', String(open));
    }
    button.addEventListener('click', function () { menu(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { menu(false); button.focus(); }
    });
  }
  var form = document.getElementById('enquiry-form');
  if (!form) return;
  var steps = Array.from(form.querySelectorAll('.step'));
  var progress = Array.from(document.querySelectorAll('.progress li'));
  var status = document.getElementById('form-status');
  var done = document.getElementById('enquiry-success');
  var submit = document.getElementById('f-submit');
  var current = 0, sending = false, submitted = false;
  var nexts = form.querySelectorAll('[data-next]'), backs = form.querySelectorAll('[data-back]');
  var ecosystems = form.querySelectorAll('input[name="ecosystem[]"]');
  var ecosystemError = document.getElementById('ecosystem-error');
  var ecosystemOther = document.getElementById('ecosystem-other');
  var ecosystemOtherBox = document.getElementById('ecosystem-other-check');
  var supportOther = document.getElementById('support-other');
  var supportOtherBox = document.getElementById('support-other-check');
  var supportChoices = form.querySelectorAll('input[name="support[]"]');
  var supportError = document.getElementById('support-error');
  form.noValidate = true;
  function showStep(index, focus) {
    current = index;
    steps.forEach(function (s, i) { s.hidden = i !== index; });
    progress.forEach(function (p, i) {
      p.classList.toggle('done', i < index);
      if (i === index) p.setAttribute('aria-current','step'); else p.removeAttribute('aria-current');
    });
    if (focus) { var legend = steps[index].querySelector('legend'); legend.tabIndex = -1; legend.focus(); }
  }
  function announce(message, type) { status.textContent = message; status.className = 'form-status ' + (type || ''); }
  function someChecked(list) { return Array.from(list).some(function (el) { return el.checked; }); }
  function groupError(list, out, message) {
    out.textContent = message;
    out.hidden = !message;
    if (message) list[0].focus();
    return !message;
  }
  function updateOther(box, input) {
    var container = input.closest('.field');
    container.hidden = !box.checked;
    input.required = box.checked;
    if (!box.checked) input.value = '';
  }
  function validate(index) {
    var step = steps[index];
    var inputs = Array.from(step.querySelectorAll('input,textarea,select'));
    for (var i=0;i<inputs.length;i++) {
      var field=inputs[i];
      if ((field.type === 'text' || field.tagName === 'TEXTAREA') && field.required && !field.value.trim()) {
        field.setCustomValidity('Please enter a response.');
      } else { field.setCustomValidity(''); }
      if (!field.checkValidity()) { field.reportValidity(); return false; }
    }
    if (index === 1 && !someChecked(ecosystems)) return groupError(ecosystems, ecosystemError, 'Choose at least one option, including Other or Not sure.');
    if (index === 2 && !someChecked(supportChoices)) return groupError(supportChoices, supportError, 'Choose a goal or select Not sure.');
    return true;
  }
  Array.from(form.querySelectorAll('input,textarea,select')).forEach(function (field) {
    field.addEventListener('input', function () { field.setCustomValidity(''); });
  });
  ecosystems.forEach(function (el) { el.addEventListener('change', function () { groupError(ecosystems,ecosystemError,''); }); });
  supportChoices.forEach(function (el) { el.addEventListener('change', function () { groupError(supportChoices,supportError,''); }); });
  ecosystemOtherBox.addEventListener('change', function () { updateOther(ecosystemOtherBox,ecosystemOther); });
  supportOtherBox.addEventListener('change', function () { updateOther(supportOtherBox,supportOther); });
  updateOther(ecosystemOtherBox,ecosystemOther);
  updateOther(supportOtherBox,supportOther);
  nexts.forEach(function (b) { b.hidden=false; b.addEventListener('click', function () { if (validate(current)) { announce(''); showStep(current+1,true); } }); });
  backs.forEach(function (b) { b.hidden=false; b.addEventListener('click', function () { announce(''); showStep(current-1,true); }); });
  document.querySelector('.progress').hidden=false;
  showStep(0,false);
  form.addEventListener('submit', function (event) {
    event.preventDefault();
    if (sending || submitted) return;
    if (current < steps.length-1) { if(validate(current)) showStep(current+1,true); return; }
    for (var i=0;i<steps.length;i++) {
      showStep(i,false);
      if(!validate(i)) { announce('Please complete the required information.','error'); return; }
    }
    showStep(steps.length-1,false);
    sending=true; submit.disabled=true; announce('Sending your discovery questionnaire…');
    var payload = {};
    new FormData(form).forEach(function (value,key) {
      if (Object.prototype.hasOwnProperty.call(payload,key)) {
        if (!Array.isArray(payload[key])) payload[key]=[payload[key]];
        payload[key].push(value);
      } else payload[key]=value;
    });
    var controller = new AbortController();
    var timeout = window.setTimeout(function () { controller.abort(); }, 20000);
    fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(payload),signal:controller.signal})
      .then(function (response) { if(!response.ok) throw new Error('Submission failed'); return response.json(); })
      .then(function (result) {
        if (!result || !result.success) throw new Error('Submission failed');
        submitted=true;
        form.hidden=true;
        document.getElementById('form-intro').hidden=true;
        document.querySelector('.progress').hidden=true;
        done.hidden=false;
        done.focus();
      })
      .catch(function () { announce('We could not confirm delivery. Your answers are still here. Check your connection and try again, or contact us by email. If you already received confirmation, please do not resubmit.','error'); })
      .finally(function () { clearTimeout(timeout); sending=false; submit.disabled=false; });
  });
})();
