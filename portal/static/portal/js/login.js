const password = document.getElementById("password");

const togglePassword = document.getElementById("togglePassword");

togglePassword.addEventListener("click", function () {
  const isHidden = password.type === "password";

  password.type = isHidden ? "text" : "password";

  this.textContent = isHidden ? "Hide" : "Show";

  this.setAttribute("aria-label", isHidden ? "Hide password" : "Show password");
});
