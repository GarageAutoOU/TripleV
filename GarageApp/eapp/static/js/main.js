document.addEventListener("DOMContentLoaded", () => {
    const reportForm = document.getElementById("reportFilterForm");
    const startDate = document.getElementById("tuNgayBaoCao");
    const endDate = document.getElementById("denNgayBaoCao");

    if (reportForm && startDate && endDate) {
        const validateDateRange = () => {
            startDate.setCustomValidity("");
            endDate.setCustomValidity("");

            if (Boolean(startDate.value) !== Boolean(endDate.value)) {
                const missingDate = startDate.value ? endDate : startDate;
                missingDate.setCustomValidity("Hãy chọn đủ ngày bắt đầu và ngày kết thúc.");
                missingDate.reportValidity();
                return false;
            }

            if (startDate.value && endDate.value && startDate.value > endDate.value) {
                endDate.setCustomValidity("Ngày kết thúc phải bằng hoặc sau ngày bắt đầu.");
                endDate.reportValidity();
                return false;
            }

            return true;
        };

        reportForm.addEventListener("submit", (event) => {
            if (!validateDateRange()) {
                event.preventDefault();
            }
        });

        [startDate, endDate].forEach((input) => {
            input.addEventListener("input", () => input.setCustomValidity(""));
            input.addEventListener("change", () => input.setCustomValidity(""));
        });
    }

    const printButton = document.getElementById("btnInBaoCao");
    if (printButton) {
        printButton.addEventListener("click", () => window.print());
    }

    const chartElement = document.getElementById("reportChart");
    const chartDataElement = document.getElementById("reportChartData");
    if (!chartElement || !chartDataElement || typeof Chart === "undefined") {
        return;
    }

    let reportData;
    try {
        reportData = JSON.parse(chartDataElement.textContent);
    } catch (error) {
        console.error("Không đọc được dữ liệu biểu đồ báo cáo.", error);
        return;
    }

    const chartType = reportData.chartType === "tron" ? "pie" : "bar";
    const pieColors = [
        "#2563eb", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6",
        "#06b6d4", "#f97316", "#14b8a6", "#64748b", "#ec4899",
        "#84cc16", "#a855f7"
    ];
    const numberFormat = new Intl.NumberFormat("vi-VN");
    const options = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: true,
                position: chartType === "pie" ? "right" : "top"
            },
            tooltip: {
                callbacks: {
                    label(context) {
                        const value = numberFormat.format(context.raw || 0);
                        return `${context.label}: ${value} đ`;
                    }
                }
            }
        }
    };

    if (chartType === "bar") {
        options.scales = {
            y: {
                beginAtZero: true,
                ticks: {
                    callback: (value) => `${numberFormat.format(value)} đ`
                }
            }
        };
    }

    const reportChart = new Chart(chartElement, {
        type: chartType,
        data: {
            labels: reportData.labels,
            datasets: [{
                label: "Doanh thu (VNĐ)",
                data: reportData.values,
                backgroundColor: chartType === "pie"
                    ? reportData.labels.map((_, index) => pieColors[index % pieColors.length])
                    : "#2563eb",
                borderRadius: chartType === "bar" ? 6 : 0
            }]
        },
        options
    });

    window.addEventListener("beforeprint", () => reportChart.resize());
});
