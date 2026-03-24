<template>
  <!-- 定义整个仪表盘容器 -->
  <div class="dashboard-container">
    <!-- 导航栏部分 -->
    <div class="nav-bar">
      <!-- 导航栏标题 -->
      <div class="nav-title">2025年广州地铁人流量分析</div>
      <!-- 导航栏中的控制选项 -->
      <div class="nav-controls">
        <!-- 选择地铁线路的下拉框 -->
        <select v-model="selectedGroup" @change="updateCharts">
          <option value="A">地铁1号线</option>
          <option value="B">地铁2号线</option>
          <option value="C">地铁3号线</option>
        </select>
        <!-- 选择时间范围的下拉框 -->
        <select v-model="selectedTime" @change="updateCharts">
          <option value="hour">按小时</option>
          <option value="day">按天</option>
          <option value="month">按月</option>
          <option value="quarter">按季度</option>
        </select>
      </div>
      <!-- 新增的时间选择区域 -->
      <div class="time-selection">
        <div class="time-selector">
          <label>小时选择:</label>
          <select v-model="selectedHour" class="scrollable-select">
            <option v-for="h in 18" :value="h + 5">{{ h + 5 }}</option>
          </select>
        </div>
        <div class="time-selector">
          <label>日期选择:</label>
          <select v-model="selectedDay" class="scrollable-select">
            <option v-for="d in 31" :value="d">{{ d }}</option>
          </select>
        </div>
        <div class="time-selector">
          <label>月份选择:</label>
          <select v-model="selectedMonth" class="scrollable-select">
            <option v-for="m in 12" :value="m">{{ m }}</option>
          </select>
        </div>
        <div class="time-selector">
          <label>季度选择:</label>
          <select v-model="selectedQuarter" class="scrollable-select">
            <option v-for="q in 4" :value="q">{{ q }}</option>
          </select>
        </div>
        <button class="query-button" @click="sendTimeData">查询</button>
      </div>
    </div>
    <!-- 加载提示 -->
    <div class="loading-overlay" v-if="loading">
      <div class="loading-spinner"></div>
      <div class="loading-text">数据加载中...</div>
    </div>

    <!-- 图表展示区域 -->
    <div class="chart-area">
      <!-- 左侧饼图区域 -->
      <div class="pie-chart" ref="pieChart"></div>

      <!-- 右侧图表区域 -->
      <div class="right-charts">
        <!-- 右上折线图或柱状图区域 -->
        <div class="line-bar-chart" ref="lineBarChart"></div>

        <!-- 右下数据展示区域 -->
        <div class="data-display">
          <h3>数据概览</h3>
          <div class="stats">
            <div class="stat-item">
              <span class="stat-label">总客流量:</span>
              <span class="stat-value">{{ formatNumber(totalTraffic) }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">最繁忙站点:</span>
              <span class="stat-value">{{ busiestStation.label }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">高峰时段:</span>
              <span class="stat-value">{{ peakTimeDisplay }}</span>
            </div>
            <div class="stat-item">
              <span class="stat-label">平均流量:</span>
              <span class="stat-value">{{ formatNumber(avgTraffic) }}</span>
            </div>
          </div>
          <div class="chart-toggle">
              <button @click="handleChartToggle(true)" :class="{ active: showLineChart }">折线图</button>
              <button @click="handleChartToggle(false)" :class="{ active: !showLineChart }">柱状图</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts';
import axios from 'axios';

export default {
  data() {
    return {
      selectedGroup: 'A',
      selectedTime: 'month',
      showLineChart: true,
      pieChart: null,
      lineBarChart: null,
      totalTraffic: 0,
      busiestStation: { label: '' },
      peakTime: 0,
      avgTraffic: 0,
      selectedHour: 6,
      selectedDay: 25,
      selectedMonth: 4,
      selectedQuarter: 1,
      stationData: {},  // 初始化 stationData
      trafficData: {},   // 初始化 trafficData
      loading: false
    };
  },
  computed: {
    peakTimeDisplay() {
      if (this.selectedTime === 'hour') {
        return `${this.peakTime}:00`;
      } else if (this.selectedTime === 'day') {
        return `第${this.peakTime}天`;
      } else if (this.selectedTime === 'week') {
        return `第${this.peakTime}周`;
      } else if (this.selectedTime === 'month') {
        return `第${this.peakTime}月`;
      } else if (this.selectedTime === 'quarter') {
        return `第${this.peakTime}季度`;
      }
      return 'N/A';
    }
  },
  mounted() {
    this.loading = true
    this.sendTimeData();
    // this.updateCharts();
  },
  methods: {
    initCharts() {
      // 销毁已存在的图表实例
      if (this.pieChart) {
        this.pieChart.dispose();
      }
      if (this.lineBarChart) {
        this.lineBarChart.dispose();
      }

      // 初始化新的图表实例
      this.pieChart = echarts.init(this.$refs.pieChart);
      this.lineBarChart = echarts.init(this.$refs.lineBarChart);

      // 添加窗口大小变化事件监听器
      window.addEventListener('resize', () => {
        this.pieChart?.resize();
        this.lineBarChart?.resize();
      });
    },

    handleChartToggle(isLineChart) {
      this.showLineChart = isLineChart;
      this.initCharts(); // 重新初始化图表
      this.updateCharts(); // 更新图表数据
    },

    // 将原始的stationsData数据再聚合，赋值给trafficData
    calculateLineTraffic(lineData) {
          const timeDimensions = ['hour', 'day', 'week', 'month', 'quarter'];
          const result = {};

          timeDimensions.forEach(dimension => {
              const trafficKey = `traffic_${dimension}`;

          if (dimension === 'hour') {
              result.hour = [];
              for (let hour = 6; hour <= 23; hour++) {
                  const totalHourTraffic = lineData.reduce((sum, station) => {
                      return sum + (station[`${trafficKey}`][hour] || 0);
                  }, 0);
                  result.hour.push({ hour: hour, traffic: totalHourTraffic });
              }
          } else if (dimension === 'day') {
              result.day = [];
              for (let day = 1; day <= 31; day++) {
                  const totalDayTraffic = lineData.reduce((sum, station) => {
                      return sum + (station[`${trafficKey}`][day] || 0);
                  }, 0);
                  result.day.push({ day: day, traffic: totalDayTraffic });
              }
          } else if (dimension === 'week') {
              result.week = lineData.reduce((sum, station) => {
                  return sum + (station[trafficKey] || 0);
              }, 0);
          } else if (dimension === 'month') {
              result.month = [];
              for (let month = 1; month <= 12; month++) {
                  const totalMonthTraffic = lineData.reduce((sum, station) => {
                      return sum + (station[`${trafficKey}`][month] || 0);
                  }, 0);
                  result.month.push({ month: month, traffic: totalMonthTraffic });
              }
          } else if (dimension === 'quarter') {
              result.quarter = [];
              for (let quarter = 1; quarter <= 4; quarter++) {
                  const totalQuarterTraffic = lineData.reduce((sum, station) => {
                      return sum + (station[`${trafficKey}`][quarter] || 0);
                  }, 0);
                  result.quarter.push({ quarter: quarter, traffic: totalQuarterTraffic });
              }
          }
          });

          return result;
      },

    // sendTimeData触发trafficData更新
    updateAllTrafficData() {
      const lines = ['A', 'B', 'C'];
      this.trafficData = {};

      lines.forEach(line => {
        if (this.stationData[line]) {
          this.trafficData[line] = this.calculateLineTraffic(this.stationData[line]);
        }
      });



    },

    // 向后端发送数据请求并更新前端数据
    sendTimeData() {
      this.loading = true

      const timeData = {
        hour: this.selectedHour,
        day: this.selectedDay,
        month: this.selectedMonth,
        quarter: this.selectedQuarter,
      };

      axios.post('/api/chart/aggregate', timeData)
          .then(response => {
            this.stationData = response.data.array;
            this.updateAllTrafficData();

            this.$nextTick(() => {
              this.initCharts();
              this.updateCharts();
            });
          })
          .catch(error => {
            console.error('Error fetching data:', error);
            this.showChartError();
          })
          .finally(() => {
            this.loading = false; // 无论成功失败都结束加载
          });
    },

   updateCharts() {
      if (!this.stationData || !this.stationData[this.selectedGroup] ||
          !this.trafficData || !this.trafficData[this.selectedGroup]) {
        console.warn('Data not ready for charts update');
        return;
      }

      try {
        this.updateStats();
        this.updatePieChart();
        this.updateLineBarChart();
      } catch (error) {
        console.error('Error updating charts:', error);
      }
    },

    updateStats() {
  const currentStations = this.stationData[this.selectedGroup];
  const currentTraffic = this.trafficData[this.selectedGroup][this.selectedTime];

  // 获取当前选择的时间点（小时/天/月/季度）
  let selectedTimePoint = null;
  if (this.selectedTime === "hour") selectedTimePoint = this.selectedHour;
  else if (this.selectedTime === "day") selectedTimePoint = this.selectedDay;
  else if (this.selectedTime === "month") selectedTimePoint = this.selectedMonth;
  else if (this.selectedTime === "quarter") selectedTimePoint = this.selectedQuarter;

  // 计算总客流量 - 对当前时间点的所有站点流量求和
  this.totalTraffic = currentStations.reduce((sum, station) => {
    const trafficValue = station[`traffic_${this.selectedTime}`][selectedTimePoint] || 0;
    return sum + trafficValue;
  }, 0);

  // 找出最繁忙站点 - 比较当前时间点的流量
  this.busiestStation = currentStations.reduce((max, station) => {
    const currentTraffic = station[`traffic_${this.selectedTime}`][selectedTimePoint] || 0;
    const maxTraffic = max[`traffic_${this.selectedTime}`][selectedTimePoint] || 0;
    return currentTraffic > maxTraffic ? station : max;
  });

  // 计算平均流量
  this.avgTraffic = currentStations.length > 0
    ? this.totalTraffic / currentStations.length
    : 0;

  // 找出高峰时段 - 需要根据当前时间维度处理
  if (this.selectedTime === 'hour') {
    // 如果是小时维度，找出流量最大的小时
    const hourTraffic = {};
    for (let hour = 6; hour <= 23; hour++) {
      hourTraffic[hour] = currentStations.reduce((sum, station) => {
        return sum + (station[`traffic_hour`][hour] || 0);
      }, 0);
    }
    this.peakTime = Object.entries(hourTraffic).reduce((a, b) => a[1] > b[1] ? a : b)[0];
  } else {
    // 其他时间维度直接使用当前选择的时间点
    this.peakTime = selectedTimePoint;
  }
},

    // ============ 更新饼状图 ===============
    updatePieChart() {
      try {
        // 1. 安全检查
        if (!this.pieChart || !this.trafficData || !this.trafficData[this.selectedGroup]) {
          console.warn('Chart or data not ready');
          return;
        }

        let time = null
        if (this.selectedTime === "hour") {time = this.selectedHour}
        else if (this.selectedTime === "day") {time = this.selectedDay}
        else if (this.selectedTime === "month") {time = this.selectedMonth}
        else if (this.selectedTime === "quarter") {time = this.selectedQuarter}

        // 2. 获取当前线路的所有记录
        const lineData = this.stationData[this.selectedGroup];
        if (!Array.isArray(lineData)) {
          console.warn('Invalid data format for selected group');
          return;
        }
        // 3. 初始化站点流量统计对象
        const stationTraffic = {};
        // console.log(lineData)

        // 4. 遍历每一行记录，累加选定时间维度的流量
        lineData.forEach(record => {
          // console.log(record.label)
          // console.log(record[`traffic_${this.selectedTime}`])

          const stationName = record.label;

          const trafficValue = record[`traffic_${this.selectedTime}`][time];

          // const trafficData = record[`traffic_${this.selectedTime}`];
          // const sum = Object.values(trafficData).reduce((acc, value) => acc + value, 0);   逻辑错误

          // console.log(sum)

          // 累加到对应站点的总流量
          stationTraffic[stationName] = (stationTraffic[stationName] || 0) + trafficValue;
        });
        // console.log(stationTraffic)

        // 5. 准备饼图数据
        const pieData = Object.entries(stationTraffic).map(([name, value]) => ({
          name,
          value
        }));

        // 6. 如果没有有效数据则显示提示
        if (pieData.length === 0) {
          this.pieChart.setOption({
            title: {
              text: '暂无数据',
              left: 'center',
              top: 'center',
              textStyle: {
                color: '#999',
                fontSize: 16
              }
            }
          });
          return;
        }

        // 7. 计算总流量用于百分比显示
        const totalTraffic = pieData.reduce((sum, item) => sum + item.value, 0);

        // 8. 设置饼图选项
        const option = {
          title: {
            text: `${this.getLineName()} ${this.getTimeDimensionName()}客流量占比`,
            left: 'center',
            subtext: `总客流量: ${this.formatNumber(totalTraffic)}人次`,
            subtextStyle: {
              fontSize: 14
            }
          },
          tooltip: {
            trigger: 'item',
            formatter: params => {
              const percent = totalTraffic > 0
                ? ((params.value / totalTraffic) * 100).toFixed(2)
                : '0';
              return `${params.seriesName}<br/>
                      ${params.name}: ${this.formatNumber(params.value)}人次<br/>
                      占比: ${percent}%`;
            }
          },
          legend: {
            orient: 'vertical',
            left: 'left',
            data: pieData.map(item => item.name)
          },
          series: [{
            name: '客流量',
            type: 'pie',
            radius: ['40%', '70%'],
            data: pieData,
            itemStyle: {
              borderRadius: 10,
              borderColor: '#fff',
              borderWidth: 2
            },
            emphasis: {
              label: {
                show: true,
                fontSize: '18',
                fontWeight: 'bold'
              }
            },
            label: {
              formatter: params => {
                const percent = totalTraffic > 0
                  ? ((params.value / totalTraffic) * 100).toFixed(1)
                  : '0';
                return `${params.name}: ${percent}%`;
              }
            },
            labelLine: {
              show: true
            }
          }]
        };

        this.pieChart.setOption(option, true);
      } catch (error) {
        console.error('Error updating pie chart:', error);
        this.showChartError();
      }
    },

    // 根据 selectedGroup 返回线路名称
    getLineName() {
      const lineMap = {
        A: '地铁1号线',
        B: '地铁2号线',
        C: '地铁3号线'
      };
      return lineMap[this.selectedGroup] || '未知线路';
    },

    // 根据 selectedTime 返回时间维度名称
    getTimeDimensionName() {
      const timeMap = {
        hour: '每小时',
        day: '每日',
        month: '每月',
        quarter: '每季度'
      };
      return timeMap[this.selectedTime] || '';
    },

    // 显示图表错误状态
    showChartError() {
      this.pieChart?.setOption({
        title: {
          text: '数据加载失败',
          left: 'center',
          top: 'center',
          textStyle: {
            color: 'red',
            fontSize: 16
          }
        }
      });
    },

    // ============ 更新折线/柱状图 ===============
    updateLineBarChart() {
      let time = null
      if (this.selectedTime === "hour") {time = this.selectedHour}
      else if (this.selectedTime === "day") {time = this.selectedDay}
      else if (this.selectedTime === "month") {time = this.selectedMonth}
      else if (this.selectedTime === "quarter") {time = this.selectedQuarter}

      const currentTraffic = this.trafficData[this.selectedGroup][this.selectedTime];

      console.log(currentTraffic[0])
      const filteredTraffic = currentTraffic.filter(item => item.traffic !== 0);

      // 准备x轴数据和系列数据
      const xAxisData = filteredTraffic.map(item => {
        // 根据不同的时间维度返回对应的标签
        switch(this.selectedTime) {
          case 'hour': return `${item.hour}:00`;
          case 'day': return `${item.day}日`;
          case 'month': return `${item.month}月`;
          case 'quarter': return `第${item.quarter}季度`;
          default: return item[this.selectedTime];
        }
      });

      const seriesData = currentTraffic.map(item => item.traffic);

      const option = {
        title: {
          text: this.getChartTitle(),
          left: 'center'
        },
        tooltip: {
          trigger: 'axis',
          axisPointer: {
            type: 'shadow'
          }
        },
        xAxis: {
          type: 'category',
          data: xAxisData,
          axisLabel: {
            interval: this.selectedTime === 'hour' ? 3 :
                     this.selectedTime === 'quarter' ? 0 :
                     Math.ceil(xAxisData.length / 12)
          }
        },
        yAxis: {
          type: 'value',
          name: '客流量'
        },
        series: [
          {
            name: '客流量',
            type: this.showLineChart ? 'line' : 'bar',
            data: seriesData,
            smooth: true,
            areaStyle: this.showLineChart ? {
              opacity: 0.3
            } : undefined,
            itemStyle: {
              color: '#42b983'
            },
            markPoint: {
              data: [
                {type: 'max', name: '最大值'},
                {type: 'min', name: '最小值'}
              ]
            },
            markLine: {
              data: [{type: 'average', name: '平均值'}]
            }
          }
        ]
      };
      this.lineBarChart.setOption(option);
    },

    getChartTitle() {
      const titles = {
        hour: '每小时客流量趋势',
        day: '每日客流量趋势',
        week: '每周客流量趋势',
        month: '每月客流量趋势',
        quarter: '每季度客流量趋势'
      };
      return titles[this.selectedTime];
    },

    // 格式化数字显示
    formatNumber(num) {
      return num.toLocaleString('zh-CN');
    }
  }
};
</script>

<style scoped>
.dashboard-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 20px;
  box-sizing: border-box;
}

.nav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #eee;
}

.nav-title {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

.nav-controls select {
  padding: 8px 12px;
  margin-left: 10px;
  border-radius: 4px;
  border: 1px solid #ddd;
  background-color: #f9f9f9;
  cursor: pointer;
}

.time-selection {
  display: flex;
  align-items: center;
  gap: 10px;
}

.time-selector {
  display: flex;
  flex-direction: column;
}

.time-selector label {
  font-size: 12px;
  margin-bottom: 4px;
  color: #666;
}

.scrollable-select {
  padding: 8px 12px;
  border-radius: 4px;
  border: 1px solid #ddd;
  background-color: #f9f9f9;
  cursor: pointer;
  max-height: 150px;
  overflow-y: auto;
}

.query-button {
  padding: 8px 16px;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: background-color 0.3s;
  margin-left: 10px;
}

.query-button:hover {
  background-color: #369f6b;
}

.chart-area {
  display: flex;
  flex: 1;
  gap: 20px;
}

.pie-chart {
  flex: 1;
  min-height: 500px;
  min-width: 500px;  /* 确保有最小宽度 */
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.right-charts {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.line-bar-chart {
  flex: 1;
  min-height: 300px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.data-display {
  padding: 20px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.data-display h3 {
  margin-top: 0;
  margin-bottom: 15px;
  color: #333;
}

.stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  padding: 10px;
  background: #f5f5f5;
  border-radius: 4px;
}

.stat-label {
  font-weight: bold;
}

.stat-value {
  color: #42b983;
}

.chart-toggle {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.chart-toggle button {
  padding: 8px 16px;
  background: #f0f0f0;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.chart-toggle button.active {
  background: #42b983;
  color: white;
}

.chart-toggle button:hover {
  background: #ddd;
}

.chart-toggle button.active:hover {
  background: #369f6b;
}

/* ===== 加载提示 ===== */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

.loading-spinner {
  width: 50px;
  height: 50px;
  border: 5px solid #f3f3f3;
  border-top: 5px solid #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 15px;
}

.loading-text {
  font-size: 18px;
  color: #42b983;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>