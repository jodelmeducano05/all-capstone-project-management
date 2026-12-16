
/* ==========================================
   CAPSTONE PROJECT MANAGEMENT SYSTEM
   COMPLETE JAVASCRIPT
========================================== */

// BACKEND API ADDRESS
const API_URL = "https://backend-production-35b91b74.up.railway.app/api";

document.addEventListener("DOMContentLoaded", function () {

    // ELEMENTS
    const loginPage = document.getElementById("loginPage");
    const mainSystem = document.getElementById("mainSystem");
    const loginSection = document.getElementById("loginSection");
    const registerSection = document.getElementById("registerSection");

    // =====================================
    // SHOW REGISTRATION
    // =====================================

    document.getElementById("showRegister").addEventListener("click", function(e) {
        e.preventDefault();

        loginSection.style.display = "none";
        registerSection.style.display = "block";
    });

    // =====================================
    // SHOW LOGIN
    // =====================================

    document.getElementById("showLogin").addEventListener("click", function(e) {
        e.preventDefault();

        registerSection.style.display = "none";
        loginSection.style.display = "block";
    });

    // =====================================
    // CREATE ACCOUNT
    // =====================================

    document.getElementById("registerForm").addEventListener("submit", async function(e) {
        e.preventDefault();

        const name = document.getElementById("registerName").value.trim();
        const email = document.getElementById("registerEmail").value.trim();
        const password = document.getElementById("registerPassword").value;
        const confirmPassword = document.getElementById("confirmPassword").value;
        const message = document.getElementById("registerMessage");

        if (password.length < 8) {
            message.textContent = "Password must be at least 8 characters.";
            return;
        }

        if (password !== confirmPassword) {
            message.textContent = "Passwords do not match!";
            return;
        }

        message.textContent = "Creating account...";

        try {
            const response = await fetch(`${API_URL}/register`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    email: email,
                    password: password
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Registration failed.");
            }

            message.textContent = "Account created successfully!";

            document.getElementById("registerForm").reset();

            setTimeout(function() {
                registerSection.style.display = "none";
                loginSection.style.display = "block";
                document.getElementById("loginMessage").textContent =
                    "You can now login using your account.";
            }, 1200);

        } catch (error) {
            message.textContent = error.message;
        }
    });

    // =====================================
    // LOGIN
    // =====================================

    document.getElementById("loginForm").addEventListener("submit", async function(e) {
        e.preventDefault();

        const email = document.getElementById("email").value.trim();
        const password = document.getElementById("password").value;
        const message = document.getElementById("loginMessage");

        message.textContent = "Logging in...";

        try {
            const response = await fetch(`${API_URL}/login`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Login failed.");
            }

            loginPage.style.display = "none";
            mainSystem.style.display = "block";

            document.getElementById("welcomeName").textContent =
                result.user.name;

            loadAllData();

        } catch (error) {
            message.textContent = error.message;
        }
    });

    // =====================================
    // LOGOUT
    // =====================================

    document.getElementById("logoutButton").addEventListener("click", function() {

        mainSystem.style.display = "none";
        loginPage.style.display = "flex";

        document.getElementById("loginForm").reset();
        document.getElementById("loginMessage").textContent = "";

        loginSection.style.display = "block";
        registerSection.style.display = "none";
    });

    // =====================================
    // NAVIGATION
    // =====================================

    const navLinks = document.querySelectorAll("[data-page]");
    const pages = document.querySelectorAll(".page");

    navLinks.forEach(link => {

        link.addEventListener("click", function(e) {
            e.preventDefault();

            const target = this.dataset.page;

            pages.forEach(page => {
                page.style.display = "none";
            });

            document.getElementById(target).style.display = "block";

        });

    });

    // =====================================
    // LOAD ALL DATA
    // =====================================

    async function loadAllData() {
        await Promise.all([
            loadProjects(),
            loadTasks(),
            loadMembers()
        ]);

        updateDashboard();
    }

    // =====================================
    // PROJECT MANAGEMENT
    // =====================================

    const projectForm = document.getElementById("projectForm");

    projectForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const name = document.getElementById("projectName").value.trim();
        const description =
            document.getElementById("projectDescription").value.trim();

        try {
            const response = await fetch(`${API_URL}/projects`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    description: description
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Unable to add project.");
            }

            projectForm.reset();
            await loadProjects();
            updateDashboard();

            alert("Project added successfully!");

        } catch (error) {
            alert(error.message);
        }
    });

    async function loadProjects() {

        try {
            const response = await fetch(`${API_URL}/projects`);

            if (!response.ok) throw new Error("Unable to load projects.");

            const projects = await response.json();
            const projectList = document.getElementById("projectList");

            projectList.innerHTML = "";

            projects.forEach(project => {

                const card = document.createElement("div");

                const title = document.createElement("h3");
                title.textContent = project.name;

                const description = document.createElement("p");
                description.textContent = project.description || "No description";

                const status = document.createElement("p");
                status.textContent = "Status: " + project.status;

                card.append(title, description, status);
                projectList.appendChild(card);
            });

        } catch (error) {
            console.error(error.message);
        }
    }

    // =====================================
    // TASK MANAGEMENT
    // =====================================

    const taskForm = document.getElementById("taskForm");

    taskForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const title = document.getElementById("taskInput").value.trim();

        try {
            const response = await fetch(`${API_URL}/tasks`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    title: title
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Unable to add task.");
            }

            taskForm.reset();
            await loadTasks();
            updateDashboard();

        } catch (error) {
            alert(error.message);
        }
    });

    async function loadTasks() {

        try {
            const response = await fetch(`${API_URL}/tasks`);

            if (!response.ok) throw new Error("Unable to load tasks.");

            const tasks = await response.json();
            const taskList = document.getElementById("taskList");

            taskList.innerHTML = "";

            tasks.forEach(task => {

                const item = document.createElement("li");
                item.textContent = task.title + " - " + task.status;

                taskList.appendChild(item);
            });

        } catch (error) {
            console.error(error.message);
        }
    }

    // =====================================
    // TEAM MEMBERS
    // =====================================

    const memberForm = document.getElementById("memberForm");

    memberForm.addEventListener("submit", async function(e) {
        e.preventDefault();

        const name = document.getElementById("memberName").value.trim();
        const email = document.getElementById("memberEmail").value.trim();

        try {
            const response = await fetch(`${API_URL}/members`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    email: email
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Unable to add member.");
            }

            memberForm.reset();
            await loadMembers();
            updateDashboard();

            alert("Team member added successfully!");

        } catch (error) {
            alert(error.message);
        }
    });

    async function loadMembers() {

        try {
            const response = await fetch(`${API_URL}/members`);

            if (!response.ok) throw new Error("Unable to load members.");

            const members = await response.json();
            const memberList = document.getElementById("memberList");

            memberList.innerHTML = "";

            members.forEach(member => {

                const card = document.createElement("div");

                const name = document.createElement("h3");
                name.textContent = member.name;

                const email = document.createElement("p");
                email.textContent = member.email;

                card.append(name, email);
                memberList.appendChild(card);
            });

        } catch (error) {
            console.error(error.message);
        }
    }

    // =====================================
    // DASHBOARD SUMMARY
    // =====================================

    function updateDashboard() {

        const projects = document.getElementById("projectList").children.length;
        const tasks = document.getElementById("taskList").children.length;
        const members = document.getElementById("memberList").children.length;

        document.getElementById("totalProjects").textContent = projects;
        document.getElementById("totalTasks").textContent = tasks;
        document.getElementById("totalMembers").textContent = members;

        document.getElementById("reportProjects").textContent = projects;
        document.getElementById("reportTasks").textContent = tasks;
        document.getElementById("reportMembers").textContent = members;
    }

});
