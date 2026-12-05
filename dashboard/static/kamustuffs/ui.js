const confirmation = document.querySelector('#action-dialog');
const confirmationTitle = document.querySelector('#confirmation-title');
const confirmationText = document.querySelector('#confirmation-text');
const confirmationSubmit = document.querySelector('#confirmation-submit');

if (typeof confirmation.showModal === 'function') {
  let pendingAction;
  document.querySelectorAll('.confirm-action').forEach((action) => {
    const trigger = action.querySelector('summary');
    trigger.addEventListener('click', (event) => {
      if (action.open) return;
      event.preventDefault();
      pendingAction = { trigger, form: action.querySelector('form') };
      confirmation.returnValue = '';
      confirmationTitle.textContent = action.dataset.confirmTitle;
      confirmationText.textContent = action.dataset.confirm;
      confirmationSubmit.textContent = action.dataset.confirmTitle;
      confirmation.showModal();
    });
  });

  confirmation.addEventListener('close', () => {
    if (!pendingAction) return;
    const { trigger, form } = pendingAction;
    pendingAction = undefined;
    trigger.focus();
    if (confirmation.returnValue === 'confirm') form.requestSubmit();
  });
}

document.querySelectorAll('.item-media img').forEach((photo) => {
  const showPlaceholder = () => {
    photo.hidden = true;
    photo.nextElementSibling.hidden = false;
    photo.parentElement.classList.add('no-photo');
  };
  photo.addEventListener('error', showPlaceholder);
  if (photo.complete && !photo.naturalWidth) showPlaceholder();
});