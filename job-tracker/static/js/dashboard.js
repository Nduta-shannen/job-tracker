// Handles inline application status changes on the employer's applicants page.
// Sends a fetch() request instead of a full form submit/page reload.

document.querySelectorAll(".status-select").forEach((select) => {
    select.addEventListener("change", (e) => {
        const appId = e.target.dataset.appId;
        const newStatus = e.target.value;

        fetch(`/employer/applications/${appId}/status`, {
            method: "POST",
            headers: { "Content-Type": "application/x-www-form-urlencoded" },
            body: `status=${encodeURIComponent(newStatus)}`,
        })
            .then((res) => res.json())
            .then((data) => {
                if (data.error) {
                    alert("Failed to update status: " + data.error);
                } else {
                    // Brief visual confirmation
                    select.style.borderColor = "#16a34a";
                    setTimeout(() => (select.style.borderColor = ""), 1000);
                }
            })
            .catch((err) => {
                console.error("Status update failed:", err);
                alert("Something went wrong updating the status.");
            });
    });
});
