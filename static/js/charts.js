function initFitScoreChart(canvasId, scores) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !scores || !scores.length) return;

  const ctx = canvas.getContext('2d');
  const labels = scores.map(s => s.segment_name || s.segment);
  const data = scores.map(s => s.display_score || s.value);

  new Chart(ctx, {
    type: 'bar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Fit Score',
        data: data,
        backgroundColor: data.map((v, i) =>
          scores[i].is_target
            ? 'rgba(63, 81, 181, 0.85)'
            : 'rgba(148, 163, 184, 0.5)'
        ),
        borderColor: data.map((v, i) =>
          scores[i].is_target
            ? '#3F51B5'
            : '#94A3B8'
        ),
        borderWidth: 1,
        borderRadius: 8,
        barPercentage: 0.6,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      indexAxis: 'y',
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => `${(ctx.raw * 100).toFixed(1)}%`
          }
        }
      },
      scales: {
        x: {
          min: 0,
          max: 1,
          ticks: {
            callback: (v) => `${(v * 100).toFixed(0)}%`
          },
          grid: {
            color: '#E2E8F0'
          }
        },
        y: {
          grid: { display: false }
        }
      }
    }
  });
}

function initMarketChart(canvasId, segments, regions) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const segmentNames = segments.map(s => s.name || s.display_name);
  const colors = [
    'rgba(63, 81, 181, 0.7)',
    'rgba(13, 148, 136, 0.7)',
    'rgba(245, 158, 11, 0.7)',
  ];

  const datasets = regions.map((region, i) => ({
    label: region.name || region.region_name || `Region ${i + 1}`,
    data: region.values || [],
    backgroundColor: colors[i % colors.length],
    borderRadius: 6,
    barPercentage: 0.7,
  }));

  new Chart(canvas, {
    type: 'bar',
    data: {
      labels: segmentNames,
      datasets: datasets,
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            usePointStyle: true,
            padding: 20,
            font: { size: 12 }
          }
        }
      },
      scales: {
        x: {
          grid: { display: false }
        },
        y: {
          beginAtZero: true,
          grid: {
            color: '#E2E8F0'
          },
          ticks: {
            callback: (v) => v.toLocaleString()
          }
        }
      }
    }
  });
}

function initResultsRadarChart(canvasId, fitScores) {
  const canvas = document.getElementById(canvasId);
  if (!canvas || !fitScores || !fitScores.length) return;

  const labels = fitScores.map(s => s.segment_name || s.segment);
  const data = fitScores.map(s => s.display_score || s.value);

  new Chart(canvas, {
    type: 'radar',
    data: {
      labels: labels,
      datasets: [{
        label: 'Fit Score',
        data: data,
        backgroundColor: 'rgba(63, 81, 181, 0.15)',
        borderColor: '#3F51B5',
        borderWidth: 2,
        pointBackgroundColor: '#3F51B5',
        pointRadius: 4,
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      },
      scales: {
        r: {
          min: 0,
          max: 1,
          ticks: {
            stepSize: 0.2,
            display: false
          },
          grid: {
            color: '#E2E8F0'
          }
        }
      }
    }
  });
}

function initScoreGauge(canvasId, value, label) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;

  const ctx = canvas.getContext('2d');
  const centerX = canvas.width / 2;
  const centerY = canvas.height / 2;
  const radius = Math.min(centerX, centerY) - 10;

  ctx.clearRect(0, 0, canvas.width, canvas.height);

  ctx.beginPath();
  ctx.arc(centerX, centerY, radius, 0.75 * Math.PI, 2.25 * Math.PI);
  ctx.lineWidth = 12;
  ctx.strokeStyle = '#E2E8F0';
  ctx.stroke();

  const angle = 0.75 * Math.PI + (value * 1.5 * Math.PI);
  const grad = ctx.createLinearGradient(0, 0, canvas.width, 0);
  grad.addColorStop(0, '#3F51B5');
  grad.addColorStop(1, '#0D9488');

  ctx.beginPath();
  ctx.arc(centerX, centerY, radius, 0.75 * Math.PI, angle);
  ctx.lineWidth = 12;
  ctx.strokeStyle = grad;
  ctx.lineCap = 'round';
  ctx.stroke();

  ctx.font = 'bold 28px Inter, ui-sans-serif, sans-serif';
  ctx.fillStyle = '#1E2A4A';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(`${(value * 100).toFixed(0)}%`, centerX, centerY - 8);

  if (label) {
    ctx.font = '600 12px Inter, ui-sans-serif, sans-serif';
    ctx.fillStyle = '#64748B';
    ctx.fillText(label, centerX, centerY + 24);
  }
}
