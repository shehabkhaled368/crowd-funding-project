document.addEventListener("DOMContentLoaded", () => {
  const toggleBtn = document.getElementById("theme-toggle");
  const body = document.body;
  const icon = toggleBtn.querySelector("i");

  //  Apply saved theme if exists
  if (localStorage.getItem("theme") === "dark") {
    body.classList.add("dark-mode");
    body.classList.remove("light-mode");
    icon.classList.replace("bi-brightness-high", "bi-moon-stars");
  } else {
    body.classList.add("light-mode");
  }

  toggleBtn.addEventListener("click", () => {
    body.classList.toggle("dark-mode");
    body.classList.toggle("light-mode");

    // Change icon
    if (body.classList.contains("dark-mode")) {
      icon.classList.replace("bi-brightness-high", "bi-moon-stars");
      localStorage.setItem("theme", "dark");
    } else {
      icon.classList.replace("bi-moon-stars", "bi-brightness-high");
      localStorage.setItem("theme", "light");
    }
  });
});
