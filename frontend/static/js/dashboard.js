
const API_BASE_URL = "http://localhost:5000";

// ========================================
// 1. LOAD DASHBOARD SUMMARY
// ========================================

async function loadDashboardSummary() {
    try {
        const response = await fetch(
            `${API_BASE_URL}/api/dashboard/summary`
        );

        if (!response.ok) {
            throw new Error("Failed to load dashboard summary");
        }

        const data = await response.json();

        document.getElementById("total-servers").textContent =
            data.total_servers;

        document.getElementById("online-servers").textContent =
            data.online_servers;

        document.getElementById("offline-servers").textContent =
            data.offline_servers;

        document.getElementById("never-checked-servers").textContent =
            data.never_checked_servers;

    } catch (error) {
        console.error("Dashboard summary error:", error);
    }
}


// ========================================
// 2. LOAD SERVER INVENTORY
// ========================================

async function loadServers() {
    try {
        const response = await fetch(
            `${API_BASE_URL}/api/servers`
        );

        if (!response.ok) {
            throw new Error("Failed to load servers");
        }

        const data = await response.json();

        const tableBody = document.getElementById(
            "server-table-body"
        );

        tableBody.innerHTML = "";

        if (data.servers.length === 0) {
            tableBody.innerHTML = `
                <tr>
                    <td colspan="6">No servers registered</td>
                </tr>
            `;
            return;
        }

        data.servers.forEach(server => {
            const row = document.createElement("tr");

            const values = [
                server.name,
                server.hostname,
                server.port,
                server.environment
            ];

            values.forEach(value => {
                const cell = document.createElement("td");
                cell.textContent = value ?? "";
                row.appendChild(cell);
            });

            // Status cell
            const statusCell = document.createElement("td");
            statusCell.id = `server-status-${server.id}`;
            statusCell.textContent = "Loading...";
            row.appendChild(statusCell);

            // Actions cell
            const actionsCell = document.createElement("td");

            const checkButton = document.createElement("button");
            checkButton.textContent = "Check Now";
            checkButton.className = "check-btn";

            checkButton.addEventListener("click", () => {
                checkServer(server.id, checkButton);
            });

            actionsCell.appendChild(checkButton);
            row.appendChild(actionsCell);

            tableBody.appendChild(row);

            loadLatestStatus(server.id);
        });

    } catch (error) {
        console.error("Server loading error:", error);
    }
}


// ========================================
// 3. UPDATE SERVER STATUS BADGE
// ========================================

function updateStatusBadge(statusCell, status) {
    statusCell.textContent = status;
    statusCell.className = "status-badge";

    if (status === "Online") {
        statusCell.classList.add("status-online");
    } else if (status === "Offline") {
        statusCell.classList.add("status-offline");
    } else {
        statusCell.classList.add("status-never-checked");
    }
}


// ========================================
// 4. LOAD LATEST HEALTH STATUS
// ========================================

async function loadLatestStatus(serverId) {
    try {
        const response = await fetch(
            `${API_BASE_URL}/api/servers/${serverId}/checks`
        );

        if (!response.ok) {
            throw new Error("Unable to retrieve health history");
        }

        const data = await response.json();

        const statusCell = document.getElementById(
            `server-status-${serverId}`
        );

        if (!statusCell) {
            return;
        }

        if (data.history.length === 0) {
            updateStatusBadge(statusCell, "Never Checked");
        } else {
            updateStatusBadge(
                statusCell,
                data.history[0].status
            );
        }

    } catch (error) {
        console.error("Health status error:", error);
    }
}


// ========================================
// 5. CHECK SERVER HEALTH
// ========================================

async function checkServer(serverId, button) {
    try {
        button.disabled = true;
        button.textContent = "Checking...";

        const response = await fetch(
            `${API_BASE_URL}/api/servers/${serverId}/check`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Health check failed");
        }

        const statusCell = document.getElementById(
            `server-status-${serverId}`
        );

        if (statusCell) {
            updateStatusBadge(statusCell, data.status);
        }

        await loadDashboardSummary();

        console.log("Health check result:", data);

    } catch (error) {
        console.error("Health check error:", error);

        alert(
            "Unable to perform health check. Please check the backend."
        );

    } finally {
        button.disabled = false;
        button.textContent = "Check Now";
    }
}


// ========================================
// 6. ADD SERVER MODAL
// ========================================

function openAddServerModal() {
    const modal = document.getElementById("add-server-modal");
    const message = document.getElementById("form-message");

    modal.style.display = "flex";
    message.textContent = "";
    message.className = "";
}

function closeAddServerModal() {
    const modal = document.getElementById("add-server-modal");

    modal.style.display = "none";

    document.getElementById("add-server-form").reset();

    const message = document.getElementById("form-message");
    message.textContent = "";
    message.className = "";
}


// ========================================
// 7. REGISTER NEW SERVER
// ========================================

async function addServer(event) {
    event.preventDefault();

    const saveButton = document.getElementById("save-server-btn");
    const message = document.getElementById("form-message");

    const name = document.getElementById("server-name").value.trim();
    const hostname = document.getElementById("server-hostname").value.trim();
    const port = Number(document.getElementById("server-port").value);
    const environment = document.getElementById("server-environment").value;
    const description = document.getElementById("server-description").value.trim();

    if (!name || !hostname || !port || !environment) {
        message.textContent = "Please fill in all required fields.";
        message.className = "error";
        return;
    }

    if (!Number.isInteger(port) || port < 1 || port > 65535) {
        message.textContent = "Please enter a valid port between 1 and 65535.";
        message.className = "error";
        return;
    }

    const serverData = {
        name,
        hostname,
        port,
        environment,
        description
    };

    try {
        saveButton.disabled = true;
        saveButton.textContent = "Saving...";

        message.textContent = "";

        const response = await fetch(
            `${API_BASE_URL}/api/servers`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(serverData)
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to register server");
        }

        message.textContent = "Server registered successfully!";
        message.className = "success";

        await loadServers();
        await loadDashboardSummary();

        setTimeout(() => {
            closeAddServerModal();
        }, 1000);

    } catch (error) {
        console.error("Add server error:", error);

        message.textContent = error.message;
        message.className = "error";

    } finally {
        saveButton.disabled = false;
        saveButton.textContent = "Save Server";
    }
}


// ========================================
// 8. INITIALIZE DASHBOARD
// ========================================

document.addEventListener("DOMContentLoaded", () => {

    // Load dashboard data
    loadDashboardSummary();
    loadServers();

    // Add Server modal events
    document.getElementById("add-server-btn")
        .addEventListener("click", openAddServerModal);

    document.getElementById("close-modal-btn")
        .addEventListener("click", closeAddServerModal);

    document.getElementById("cancel-modal-btn")
        .addEventListener("click", closeAddServerModal);

    document.getElementById("add-server-form")
        .addEventListener("submit", addServer);

    // Close modal when clicking outside
    document.getElementById("add-server-modal")
        .addEventListener("click", event => {
            if (event.target.id === "add-server-modal") {
                closeAddServerModal();
            }
        });

});
