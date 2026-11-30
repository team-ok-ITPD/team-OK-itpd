// [Student Dev] Forms marked data-busy-form: show that work is running and block double submits

document.querySelectorAll("[data-busy-form]").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector("[data-busy-label]");
    if (!button) {
      return;
    }
    // Disable after the browser has collected the form, so the request still goes out.
    setTimeout(() => {
      button.disabled = true;
      button.textContent = button.dataset.busyLabel;
      button.setAttribute("aria-busy", "true");
    });
    // A form that opens in a new tab leaves this page here: give the button back.
    if (form.target === "_blank") {
      const label = button.textContent;
      setTimeout(() => {
        button.disabled = false;
        button.textContent = label;
        button.removeAttribute("aria-busy");
      }, 4000);
    }
  });
});
