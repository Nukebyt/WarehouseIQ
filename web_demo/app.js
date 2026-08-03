const warehouseData = {
  "Central Hub": {
    volume: [980, 1020, 1080, 1095, 1120, 1180, 1210, 1250, 1300, 1340, 1320, 1380, 1420, 1450, 1485, 1500, 1525, 1550, 1580, 1600, 1620, 1640, 1655, 1680, 1700, 1725, 1740, 1755, 1765, 1780],
    status: [840, 60, 45, 35],
    performance: [94, 82]
  },
  "East Coast Depot": {
    volume: [740, 785, 820, 845, 870, 905, 940, 970, 995, 1020, 1040, 1065, 1080, 1095, 1110, 1125, 1140, 1155, 1170, 1185, 1200, 1210, 1225, 1235, 1245, 1260, 1270, 1280, 1290, 1305],
    status: [620, 55, 30, 35],
    performance: [88, 76]
  },
  "West Fulfillment": {
    volume: [520, 540, 560, 575, 590, 610, 626, 640, 655, 670, 685, 700, 715, 728, 740, 754, 768, 782, 798, 812, 828, 844, 860, 876, 890, 902, 920, 936, 950, 965],
    status: [430, 35, 22, 18],
    performance: [91, 79]
  },
  "South Gateway": {
    volume: [680, 705, 730, 745, 760, 780, 795, 810, 825, 840, 855, 870, 885, 895, 910, 925, 940, 955, 970, 985, 1000, 1015, 1030, 1045, 1060, 1075, 1090, 1105, 1120, 1135],
    status: [560, 45, 28, 25],
    performance: [90, 80]
  }
};

const defaultDays = 30;
const labels = Array.from({ length: defaultDays }, (_, i) => `Day ${i + 1}`);

const volumeCtx = document.getElementById("volumeChart").getContext("2d");
const statusCtx = document.getElementById("statusChart").getContext("2d");
const performanceCtx = document.getElementById("performanceChart").getContext("2d");

const createVolumeChart = (data) => new Chart(volumeCtx, {
  type: "line",
  data: {
    labels,
    datasets: [{
      label: "Order Volume",
      data,
      borderColor: "rgba(59, 130, 246, 0.95)",
      backgroundColor: "rgba(59, 130, 246, 0.18)",
      fill: true,
      tension: 0.36,
      pointRadius: 2,
      borderWidth: 3
    }]
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      x: { grid: { color: "rgba(148, 163, 184, 0.12)" }, ticks: { color: "#cbd5e1" } },
      y: { beginAtZero: true, grid: { color: "rgba(148, 163, 184, 0.12)" }, ticks: { color: "#cbd5e1" } }
    },
    plugins: {
      legend: { display: false },
      tooltip: { mode: "index", intersect: false }
    }
  }
});

const createStatusChart = (data) => new Chart(statusCtx, {
  type: "doughnut",
  data: {
    labels: ["Completed", "Pending", "Delayed", "Cancelled"],
    datasets: [{
      data,
      backgroundColor: [
        "rgba(34, 197, 94, 0.95)",
        "rgba(59, 130, 246, 0.88)",
        "rgba(245, 158, 11, 0.88)",
        "rgba(239, 68, 68, 0.88)"
      ],
      borderWidth: 0
    }]
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "bottom",
        labels: { color: "#cbd5e1", boxWidth: 16, padding: 16 }
      }
    }
  }
});

const createPerformanceChart = (data) => new Chart(performanceCtx, {
  type: "bar",
  data: {
    labels: ["Completed %", "Delayed %"],
    datasets: [{
      label: "Fulfillment Performance",
      data,
      backgroundColor: ["rgba(59, 130, 246, 0.95)", "rgba(245, 158, 11, 0.85)"],
      borderRadius: 12,
      barThickness: 34
    }]
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    scales: {
      x: { ticks: { color: "#cbd5e1" }, grid: { display: false } },
      y: { beginAtZero: true, max: 100, ticks: { color: "#cbd5e1" }, grid: { color: "rgba(148, 163, 184, 0.12)" } }
    },
    plugins: {
      legend: { display: false },
      tooltip: { callbacks: { label: (ctx) => `${ctx.parsed.y}%` } }
    }
  }
});

let volumeChart = createVolumeChart(combineVolumeData());
let statusChart = createStatusChart(combineStatusData());
let performanceChart = createPerformanceChart(combinePerformanceData());

const warehouseInputs = Array.from(document.querySelectorAll('input[name="warehouse"]'));
const dateRangeSelect = document.getElementById("dateRange");

warehouseInputs.forEach((checkbox) => checkbox.addEventListener("change", refreshDashboard));
dateRangeSelect.addEventListener("change", refreshDashboard);

function getSelectedWarehouses() {
  return warehouseInputs.filter((input) => input.checked).map((input) => input.value);
}

function combineVolumeData() {
  const selected = getSelectedWarehouses();
  if (!selected.length) return Array(defaultDays).fill(0);

  return labels.map((_, index) => {
    return selected.reduce((sum, warehouse) => sum + warehouseData[warehouse].volume[index], 0);
  });
}

function combineStatusData() {
  const selected = getSelectedWarehouses();
  if (!selected.length) return [0, 0, 0, 0];

  return selected.reduce((acc, warehouse) => {
    const values = warehouseData[warehouse].status;
    return acc.map((current, idx) => current + values[idx]);
  }, [0, 0, 0, 0]);
}

function combinePerformanceData() {
  const selected = getSelectedWarehouses();
  if (!selected.length) return [0, 0];

  const totals = selected.reduce((acc, warehouse) => {
    const values = warehouseData[warehouse].performance;
    return [acc[0] + values[0], acc[1] + values[1]];
  }, [0, 0]);

  return selected.length ? totals.map((value) => Math.round(value / selected.length)) : totals;
}

function scaleDataToRange(data, days) {
  return data.slice(-days).map((value) => Math.round(value * (days / defaultDays) + 10 * Math.random()));
}

function refreshDashboard() {
  const days = Number(dateRangeSelect.value);
  const selected = getSelectedWarehouses();
  const combinedVolume = combineVolumeData().slice(-days);
  const volumeLabels = Array.from({ length: days }, (_, i) => `Day ${i + 1}`);

  volumeChart.data.labels = volumeLabels;
  volumeChart.data.datasets[0].data = combinedVolume;
  volumeChart.update();

  statusChart.data.datasets[0].data = combineStatusData();
  statusChart.update();

  performanceChart.data.datasets[0].data = combinePerformanceData();
  performanceChart.update();
}

refreshDashboard();