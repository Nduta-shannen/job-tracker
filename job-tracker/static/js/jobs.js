// Live-filters the job list on /jobs by calling the /api/jobs JSON endpoint
// and re-rendering the results without a full page reload.

const searchInput = document.getElementById("search");
const locationInput = document.getElementById("location");
const typeSelect = document.getElementById("job_type");
const resultsEl = document.getElementById("job-results");

let debounceTimer = null;

function fetchAndRender() {
    const params = new URLSearchParams({
        search: searchInput.value.trim(),
        location: locationInput.value.trim(),
        type: typeSelect.value,
    });

    fetch(`/api/jobs?${params.toString()}`)
        .then((res) => res.json())
        .then((jobs) => renderJobs(jobs))
        .catch((err) => console.error("Failed to fetch jobs:", err));
}

function renderJobs(jobs) {
    if (jobs.length === 0) {
        resultsEl.innerHTML = '<div class="empty-state">No jobs match your search.</div>';
        return;
    }

    resultsEl.innerHTML = jobs
        .map(
            (job) => `
        <div class="card job-card">
            <div>
                <a href="/jobs/${job.id}"><h3>${escapeHtml(job.title)}</h3></a>
                <div class="job-meta">
                    ${escapeHtml(job.company_name)} &middot; ${escapeHtml(job.location)}
                    ${job.salary_range ? " &middot; " + escapeHtml(job.salary_range) : ""}
                </div>
            </div>
            <span class="badge">${formatType(job.job_type)}</span>
        </div>`
        )
        .join("");
}

function formatType(type) {
    return type
        .split("-")
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

function debounce(fn, delay) {
    return (...args) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => fn(...args), delay);
    };
}

const debouncedFetch = debounce(fetchAndRender, 300);

searchInput.addEventListener("input", debouncedFetch);
locationInput.addEventListener("input", debouncedFetch);
typeSelect.addEventListener("change", fetchAndRender);
