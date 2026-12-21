
const API_BASE = "/api";

const messagesContainer = document.getElementById("messages");
const messageInput = document.getElementById("messageInput");
const chatForm = document.getElementById("chatForm");
const sendButton = document.getElementById("sendButton");
const welcomeScreen = document.getElementById("welcomeScreen");


// --------------------------------------------------
// NAVIGATION
// --------------------------------------------------

const navItems = document.querySelectorAll(".nav-item");

const views = {
    chat: document.getElementById("chatView"),
    dashboard: document.getElementById("dashboardView"),
    jobs: document.getElementById("jobsView")
};

const pageInformation = {
    chat: {
        title: "AI Assistant",
        subtitle: "Ask questions about air quality using natural language."
    },
    dashboard: {
        title: "Analytics Dashboard",
        subtitle: "Explore stored data and generated visualizations."
    },
    jobs: {
        title: "Extraction History",
        subtitle: "Monitor previous data extraction and storage jobs."
    }
};


function showView(viewName) {

    Object.values(views).forEach(view => {
        view.classList.remove("active");
    });

    views[viewName].classList.add("active");

    navItems.forEach(item => {
        item.classList.toggle(
            "active",
            item.dataset.view === viewName
        );
    });

    document.getElementById("pageTitle").textContent =
        pageInformation[viewName].title;

    document.getElementById("pageSubtitle").textContent =
        pageInformation[viewName].subtitle;

    if (viewName === "dashboard") {
        loadOverview();
        loadCharts();
    }

    if (viewName === "jobs") {
        loadJobs();
    }
}


navItems.forEach(item => {
    item.addEventListener("click", () => {
        showView(item.dataset.view);
    });
});


// --------------------------------------------------
// CHAT MESSAGE RENDERING
// --------------------------------------------------

function addMessage(text, sender, isError = false) {

    welcomeScreen.style.display = "none";

    const message = document.createElement("div");

    message.className = `message ${sender}`;

    if (isError) {
        message.classList.add("error");
    }

    // textContent prevents model output from being
    // interpreted as executable HTML.
    message.textContent = text;

    messagesContainer.appendChild(message);

    messagesContainer.scrollTop =
        messagesContainer.scrollHeight;

    return message;
}


// --------------------------------------------------
// SEND MESSAGE TO FASTAPI
// --------------------------------------------------

async function sendMessage(messageText) {

    const message = messageText.trim();

    if (!message) return;

    addMessage(message, "user");

    messageInput.value = "";
    messageInput.style.height = "auto";

    sendButton.disabled = true;

    const loadingMessage = addMessage(
        "The Orchestrator is processing your request...",
        "assistant"
    );

    try {

        const response = await fetch(`${API_BASE}/chat`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                message: message
            })

        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.detail || "Request failed."
            );
        }

        loadingMessage.remove();

        const finalText =
            result.response ||
            "The agent completed the request.";

        addMessage(finalText, "assistant");

        // Refresh the chart list and overview after a
        // request that may have generated a dashboard.
        loadCharts();
        loadOverview();

    } catch (error) {

        loadingMessage.remove();

        addMessage(
            `Error: ${error.message}`,
            "assistant",
            true
        );

    } finally {

        sendButton.disabled = false;
        messageInput.focus();

    }
}


chatForm.addEventListener("submit", event => {

    event.preventDefault();

    sendMessage(messageInput.value);

});


// --------------------------------------------------
// CHAT INPUT
// --------------------------------------------------

messageInput.addEventListener("input", () => {

    messageInput.style.height = "auto";

    messageInput.style.height =
        Math.min(messageInput.scrollHeight, 130) + "px";

});


messageInput.addEventListener("keydown", event => {

    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }

});


// --------------------------------------------------
// SUGGESTED PROMPTS
// --------------------------------------------------

document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", () => {

        const prompt = button.dataset.prompt;

        sendMessage(prompt);

    });

});


// --------------------------------------------------
// NEW CHAT
// --------------------------------------------------

document.getElementById("newChatButton")
    .addEventListener("click", () => {

        messagesContainer.innerHTML = "";

        welcomeScreen.style.display = "block";

        messageInput.value = "";

        showView("chat");

    });


// --------------------------------------------------
// SYSTEM HEALTH
// --------------------------------------------------

async function loadHealth() {

    const statusElement =
        document.getElementById("connectionStatus");

    try {

        const response = await fetch(`${API_BASE}/health`);

        if (!response.ok) {
            throw new Error("Health check failed");
        }

        const result = await response.json();

        statusElement.textContent =
            result.database === "connected"
                ? "System operational"
                : "Database unavailable";

    } catch (error) {

        statusElement.textContent = "System unavailable";

    }

}


// --------------------------------------------------
// DATABASE OVERVIEW
// --------------------------------------------------

async function loadOverview() {

    try {

        const response = await fetch(`${API_BASE}/overview`);

        if (!response.ok) {
            throw new Error("Could not load overview");
        }

        const data = await response.json();

        document.getElementById("locationCount").textContent =
            data.locations ?? 0;

        document.getElementById("sensorCount").textContent =
            data.sensors ?? 0;

        document.getElementById("measurementCount").textContent =
            data.measurements ?? 0;

        document.getElementById("jobCount").textContent =
            data.extraction_jobs ?? 0;

    } catch (error) {

        console.error("Overview error:", error);

    }

}


document.getElementById("refreshOverview")
    .addEventListener("click", loadOverview);


// --------------------------------------------------
// GENERATED CHARTS
// --------------------------------------------------

async function loadCharts() {

    const chartGrid = document.getElementById("chartGrid");

    try {

        const response = await fetch(`${API_BASE}/charts`);

        if (!response.ok) {
            throw new Error("Could not load charts");
        }

        const result = await response.json();

        chartGrid.innerHTML = "";

        if (!result.charts || result.charts.length === 0) {

            chartGrid.innerHTML = `
                <div class="empty-state">
                    No charts generated yet.
                    Ask the AI Assistant to create a dashboard.
                </div>
            `;

            return;
        }

        result.charts.forEach(chart => {

            const card = document.createElement("div");

            card.className = "chart-card";

            const heading = document.createElement("h3");
            heading.textContent = chart.name;

            const description = document.createElement("p");
            description.textContent = "Interactive Plotly visualization";

            const link = document.createElement("a");
            link.href = chart.url;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.textContent = "Open visualization →";

            card.appendChild(heading);
            card.appendChild(description);
            card.appendChild(link);

            chartGrid.appendChild(card);

        });

    } catch (error) {

        chartGrid.innerHTML = `
            <div class="empty-state">
                Could not load generated charts.
            </div>
        `;

        console.error("Chart error:", error);

    }

}


// --------------------------------------------------
// EXTRACTION JOB HISTORY
// --------------------------------------------------

async function loadJobs() {

    const tableBody = document.getElementById("jobsTable");

    try {

        const response = await fetch(`${API_BASE}/jobs`);

        if (!response.ok) {
            throw new Error("Could not load extraction jobs");
        }

        const result = await response.json();

        tableBody.innerHTML = "";

        if (!result.jobs || result.jobs.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="7">No extraction jobs found.</td>
                </tr>
            `;

            return;
        }

        result.jobs.forEach(job => {

            const row = document.createElement("tr");

            const dateRange =
                `${job.start_date || "-"} to ${job.end_date || "-"}`;

            const values = [
                job.job_id,
                job.city,
                dateRange,
                job.locations_count,
                job.sensors_count,
                job.records_stored
            ];

            values.forEach(value => {

                const cell = document.createElement("td");
                cell.textContent = value ?? "-";
                row.appendChild(cell);

            });

            const statusCell = document.createElement("td");

            const badge = document.createElement("span");

            badge.className =
                job.status === "failed"
                    ? "status-badge failed"
                    : "status-badge";

            badge.textContent = job.status;

            statusCell.appendChild(badge);
            row.appendChild(statusCell);

            tableBody.appendChild(row);

        });

    } catch (error) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="7">Could not load extraction history.</td>
            </tr>
        `;

        console.error("Jobs error:", error);

    }

}


document.getElementById("refreshJobs")
    .addEventListener("click", loadJobs);


// --------------------------------------------------
// INITIALIZATION
// --------------------------------------------------

document.addEventListener("DOMContentLoaded", () => {

    loadHealth();
    loadOverview();
    loadCharts();

});
