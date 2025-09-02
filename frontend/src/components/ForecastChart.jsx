
import React from 'react';
import { Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend } from 'chart.js';
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Legend);
export default function ForecastChart({dates=[], values=[]}){
  const data = { labels: dates, datasets: [{ label: 'Forecast', data: values, tension: 0.35 }] };
  const options = { responsive: true, plugins: { legend: {display: false} } };
  return <Line data={data} options={options} />;
}
