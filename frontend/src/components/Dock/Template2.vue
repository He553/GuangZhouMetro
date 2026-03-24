<template>
  <div class="template2-container">
    <h1>Analytics Dashboard</h1>
    <div class="dashboard">
      <div class="chart-container">
        <h2>Monthly Sales</h2>
        <div class="chart" ref="salesChart"></div>
      </div>
      <div class="chart-container">
        <h2>User Activity</h2>
        <div class="chart" ref="activityChart"></div>
      </div>
      <div class="metrics">
        <div class="metric-card">
          <h3>Total Revenue</h3>
          <div class="value">$12,345</div>
          <div class="change positive">+12% from last month</div>
        </div>
        <div class="metric-card">
          <h3>Active Users</h3>
          <div class="value">1,234</div>
          <div class="change positive">+5% from last month</div>
        </div>
        <div class="metric-card">
          <h3>Conversion Rate</h3>
          <div class="value">3.2%</div>
          <div class="change negative">-0.5% from last month</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  mounted() {
    // 模拟图表渲染
    this.renderCharts()
  },
  methods: {
    renderCharts() {
      // 这里应该是实际图表库的渲染代码
      // 由于没有实际引入图表库，我们只是模拟一下
      const salesChart = this.$refs.salesChart
      const activityChart = this.$refs.activityChart

      if (salesChart && activityChart) {
        salesChart.innerHTML = `
          <div style="height: 200px; display: flex; align-items: flex-end; justify-content: space-around;">
            ${[50, 80, 120, 90, 150, 200, 180, 220, 190, 250, 300, 280].map(height => `
              <div style="width: 20px; height: ${height}px; background-color: #42b983; margin: 0 2px;"></div>
            `).join('')}
          </div>
        `

        activityChart.innerHTML = `
          <div style="height: 200px; display: flex; align-items: center; justify-content: center;">
            <div style="width: 150px; height: 150px; border-radius: 50%;
              background: conic-gradient(
                #42b983 0% 30%,
                #2196F3 30% 60%,
                #9C27B0 60% 80%,
                #FF9800 80% 100%
              );
              display: flex;
              align-items: center;
              justify-content: center;
            ">
              <div style="width: 100px; height: 100px; background: white; border-radius: 50%;"></div>
            </div>
          </div>
          <div style="display: flex; justify-content: center; gap: 20px; margin-top: 10px;">
            <div><span style="display: inline-block; width: 10px; height: 10px; background-color: #42b983; margin-right: 5px;"></span> New</div>
            <div><span style="display: inline-block; width: 10px; height: 10px; background-color: #2196F3; margin-right: 5px;"></span> Returning</div>
            <div><span style="display: inline-block; width: 10px; height: 10px; background-color: #9C27B0; margin-right: 5px;"></span> Inactive</div>
          </div>
        `
      }
    }
  }
}
</script>

<style scoped>
.template2-container {
  padding: 20px;
  height: 100%;
}

.dashboard {
  margin-top: 20px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-gap: 20px;
}

.chart-container {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.chart {
  height: 250px;
  margin-top: 15px;
}

.metrics {
  grid-column: 1 / -1;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-gap: 20px;
}

.metric-card {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.metric-card h3 {
  margin-top: 0;
  color: #7f8c8d;
  font-size: 16px;
}

.metric-card .value {
  font-size: 28px;
  font-weight: bold;
  margin: 10px 0;
}

.metric-card .change {
  font-size: 12px;
}

.metric-card .change.positive {
  color: #4CAF50;
}

.metric-card .change.negative {
  color: #F44336;
}
</style>