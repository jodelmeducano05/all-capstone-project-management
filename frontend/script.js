
// CAPSTONE PROJECT MANAGEMENT SYSTEM

document.addEventListener("DOMContentLoaded", function () {

    console.log("Capstone Project Management System Loaded!");

    // Navigation
    const navLinks = document.querySelectorAll("[data-page]");
    const pages = document.querySelectorAll(".page");

    navLinks.forEach(link => {
        link.addEventListener("click", function () {

            const target = this.dataset.page;

            pages.forEach(page => {
                page.style.display = "none";
            });

            const selectedPage = document.getElementById(target);

            if (selectedPage) {
                selectedPage.style.display = "block";
            }
        });
    });

    // Task Management
    const taskForm = document.getElementById("taskForm");
    const taskInput = document.getElementById("taskInput");
    const taskList = document.getElementById("taskList");

    if (taskForm && taskInput && taskList) {

        taskForm.addEventListener("submit", function (event) {
            event.preventDefault();

            const taskName = taskInput.value.trim();

            if (taskName === "") {
                alert("Please enter a task!");
                return;
            }

            const task = document.createElement("li");
            task.textContent = taskName;

            const deleteButton = document.createElement("button");
            deleteButton.textContent = "Delete";

            deleteButton.addEventListener("click", function () {
                task.remove();
            });

            task.appendChild(deleteButton);
            taskList.appendChild(task);

            taskInput.value = "";
        });
    }

});
