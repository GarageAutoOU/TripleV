// <!-- Thư viện Chart.js để vẽ biểu đồ đường đơn giản -->
// <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
// <script>
//     const ctx = document.getElementById('revenueChart');
//     new Chart(ctx, {
//         type: 'line',
//         data: {
//             // Dữ liệu tạm thời để trống, sau này truyền từ Flask sang
//             labels: {{ labels | tojson }},
//             datasets: [{
//                 label: 'Doanh thu (VNĐ)',
//                 data: {{ values | tojson }},
//                 borderColor: '#2563eb',
//                 backgroundColor: 'rgba(37, 99, 235, 0.1)',
//                 tension: 0.4,
//                 fill: true
//             }]
//         },
//         options: {
//             responsive: true,
//             plugins: {
//                 legend: { display: false }
//             }
//         }
//     });
// </script>