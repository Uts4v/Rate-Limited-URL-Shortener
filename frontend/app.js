const API_BASE = "http://127.0.0.1:8000";

const urlInput = document.getElementById("urlInput");
const shortenBtn = document.getElementById("shortenBtn");
const result = document.getElementById("result");
const rateLimitMessage = document.getElementById("rateLimitMessage");
const urlList = document.getElementById("urlList");
const refreshBtn = document.getElementById("refreshBtn");
const chartCanvas = document.getElementById("chart");
const chartHint = document.getElementById("chartHint");

let chart = null;
let currentAlias = null;

async function loadChart(alias) {
  try {
    const response = await fetch(`${API_BASE}/api/analytics/?alias=${alias}`);
    const data = await response.json();

    const series = data.chart_7_days || [];
    if (!Array.isArray(series) || series.length === 0) {
      throw new Error("No chart data returned from /api/analytics/");
    }

    const labels = series.map((item) => item.date);
    const clicks = series.map((item) => item.clicks);

    if (chart) chart.destroy();
    chartHint.classList.add("hidden");

    chart = new Chart(chartCanvas, {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: `Clicks - ${alias}`,
            data: clicks,
            tension: 0.3,
            fill: true,
            borderColor: "#1a1916",
            backgroundColor: "rgba(26,25,22,0.06)",
            pointBackgroundColor: "#1a1916",
            pointRadius: 3,
            pointHoverRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: (ctx) => ` ${ctx.raw} click${ctx.raw !== 1 ? "s" : ""}`,
            },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: {
              font: { family: "'DM Mono', monospace", size: 10 },
              color: "#8a887f",
            },
          },
          y: {
            beginAtZero: true,
            grid: { color: "rgba(0,0,0,0.04)" },
            ticks: {
              font: { family: "'DM Mono', monospace", size: 10 },
              color: "#8a887f",
              stepSize: 1,
            },
          },
        },
      },
    });
  } catch (err) {
    console.error("Chart load failed:", err);
  }
}

async function loadURLs() {
  try {
    const response = await fetch(`${API_BASE}/api/analytics/`);
    const data = await response.json();

    urlList.innerHTML = "";

    (data.results || []).forEach((url) => {
      const li = document.createElement("li");
      li.innerHTML = `
        <span class="alias">${url.alias}</span>
        <span class="clicks">${url.clicks_count} click${url.clicks_count !== 1 ? "s" : ""}</span>
      `;

      li.addEventListener("click", () => {
        document
          .querySelectorAll("#urlList li")
          .forEach((el) => el.classList.remove("active"));

        li.classList.add("active");
        currentAlias = url.alias;
        loadChart(url.alias);
      });

      urlList.appendChild(li);
    });
  } catch (err) {
    console.error("Failed to load URLs:", err);
  }
}

shortenBtn.addEventListener("click", async () => {
  const url = urlInput.value.trim();
  if (!url) {
    rateLimitMessage.textContent = "Please enter a URL.";
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/api/shorten/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();

    if (!response.ok && response.status !== 429) {
      rateLimitMessage.textContent = data.error || "Request failed.";
      return;
    }

    if (response.status === 429) {
      let seconds = Number(data.retry_after) || 0;

      shortenBtn.disabled = true;
      rateLimitMessage.textContent = `Rate limit exceeded. Try again in ${seconds}s`;

      const interval = setInterval(() => {
        seconds -= 1;
        rateLimitMessage.textContent = `Rate limit exceeded. Try again in ${seconds}s`;

        if (seconds <= 0) {
          clearInterval(interval);
          shortenBtn.disabled = false;
          rateLimitMessage.textContent = "";
        }
      }, 1000);

      return;
    }

    result.innerHTML = `Short URL: <a href="${data.short_url}" target="_blank" rel="noreferrer">${data.short_url}</a>`;
    urlInput.value = "";
    rateLimitMessage.textContent = "";

    loadURLs();
  } catch (err) {
    console.error(err);
    alert("Something went wrong. Is the backend running?");
  }
});

refreshBtn.addEventListener("click", async () => {
  await loadURLs();
  if (currentAlias) loadChart(currentAlias);
});

loadURLs();
