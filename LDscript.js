// Demo Users
const users = [
  { username: "student1", password: "123", role: "student" },
  { username: "faculty1", password: "123", role: "faculty" },
  { username: "admin1", password: "123", role: "admin" },
];

// Handle Login
document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const username = document.getElementById("username").value;
      const password = document.getElementById("password").value;
      const role = document.getElementById("role").value;

      const user = users.find(
        (u) =>
          u.username === username && u.password === password && u.role === role
      );

      if (user) {
        localStorage.setItem("loggedInUser", JSON.stringify(user));
        window.location.href = "dashboard.html";
      } else {
        document.getElementById("errorMsg").textContent =
          "Invalid credentials!";
      }
    });
  }

  // Dashboard Role-based UI
  const dashboardTitle = document.getElementById("dashboardTitle");
  const navMenu = document.getElementById("navMenu");

  if (dashboardTitle && navMenu) {
    const user = JSON.parse(localStorage.getItem("loggedInUser"));
    if (!user) {
      window.location.href = "login.html";
      return;
    }

    dashboardTitle.textContent = `Welcome ${user.role.toUpperCase()}`;
    let menuItems = "";

    if (user.role === "student") {
      menuItems = `
        <li><a href="results.html">Results</a></li>
        <li><a href="assignments.html">Assignments</a></li>
        <li><a href="profile.html">Profile</a></li>
      `;
    } else if (user.role === "faculty") {
      menuItems = `
        <li><a href="assignments.html">Assignments</a></li>
        <li><a href="notices.html">Notices</a></li>
      `;
    } else if (user.role === "admin") {
      menuItems = `
        <li><a href="admin.html">Manage System</a></li>
        <li><a href="notices.html">Notices</a></li>
      `;
    }

    navMenu.innerHTML = menuItems;
  }
});

// Logout
function logout() {
  localStorage.removeItem("loggedInUser");
  window.location.href = "login.html";
}
