// script.js - frontend logic to fetch forecast, render table/chart and auto-download Excel

document.addEventListener("DOMContentLoaded", () => {
  const generateBtn = document.getElementById("generateBtn");
  const downloadBtn = document.getElementById("downloadExcelBtn");
  const queryInput = document.getElementById("queryInput");
  const tbody = document.querySelector("#forecastTable tbody");
  const chartCanvas = document.getElementById("revenueChart");
  let revenueChart = null;

  generateBtn.addEventListener("click", () => getForecast());
  downloadBtn.addEventListener("click", () => generateExcel());

  // initial load
  getForecast();

  async function getForecast() {
    const query = queryInput.value || "both";
    try {
      const resp = await fetch(`http://127.0.0.1:8000/forecast?query=${encodeURIComponent(query)}`);
      if (!resp.ok) throw new Error(`Server returned ${resp.status}`);
      const payload = await resp.json();

      const large = payload.forecasts.large_customers || [];
      const smb = payload.forecasts.smb_customers || [];

      // clear table
      tbody.innerHTML = "";

      const labels = [];
      const dataLarge = [];
      const dataSmb = [];
      const dataTotal = [];

      // assume both arrays have same length (both built with same horizon)
      const rows = Math.max(large.length, smb.length);
      for (let i = 0; i < rows; i++) {
        const L = large[i] || { Month: i + 1, New_Customers: 0, Total_Customers: 0, Revenue: 0 };
        const S = smb[i] || { Month: i + 1, New_Customers: 0, Total_Customers: 0, Revenue: 0 };

        const totalRevenue = (Number(L.Revenue) || 0) + (Number(S.Revenue) || 0);

        const tr = document.createElement("tr");
        tr.innerHTML = `
          <td>${L.Month}</td>
          <td>${L.New_Customers}</td>
          <td>${L.Total_Customers}</td>
          <td>${S.Total_Customers}</td>
          <td>${(Number(L.Revenue) || 0).toFixed(2)}</td>
          <td>${(Number(S.Revenue) || 0).toFixed(2)}</td>
          <td>${totalRevenue.toFixed(2)}</td>
        `;
        tbody.appendChild(tr);

        labels.push(L.Month);
        dataLarge.push(Number(L.Revenue) || 0);
        dataSmb.push(Number(S.Revenue) || 0);
        dataTotal.push(totalRevenue);
      }

      // render chart
      if (revenueChart) revenueChart.destroy();
      revenueChart = new Chart(chartCanvas, {
        type: "line",
        data: {
          labels: labels,
          datasets: [
            { label: "Revenue Large", data: dataLarge, fill: false },
            { label: "Revenue SMB", data: dataSmb, fill: false },
            { label: "Total Revenue", data: dataTotal, fill: false }
          ]
        },
        options: {
          responsive: true,
          interaction: { mode: "index", intersect: false },
          plugins: { legend: { display: true } },
          scales: { y: { beginAtZero: true } }
        }
      });
    } catch (err) {
      console.error("Error fetching forecast:", err);
      alert("Failed to fetch forecast. Check backend is running (http://127.0.0.1:8000).");
    }
  }

  async function generateExcel() {
    const query = queryInput.value || "both";
    try {
      const resp = await fetch(`http://127.0.0.1:8000/generate_excel?query=${encodeURIComponent(query)}`);
      if (!resp.ok) {
        const errText = await resp.text();
        throw new Error(`Server error ${resp.status}: ${errText}`);
      }
      const data = await resp.json();
      const downloadUrl = data.download_link;

      // trigger download
      const a = document.createElement("a");
      a.href = downloadUrl;
      a.download = downloadUrl.split("/").pop();
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);

      console.log("Download started:", downloadUrl);
    } catch (err) {
      console.error("Error generating Excel:", err);
      alert("Failed to generate Excel. See console for details.");
    }
  }
});
