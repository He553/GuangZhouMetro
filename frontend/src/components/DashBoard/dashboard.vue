<template>
  <!-- 定义整个仪表盘容器 -->
  <div class="dashboard-container">
    <!-- 导航栏部分 -->
    <div class="nav-bar">
      <!-- 导航栏标题 -->
      <div class="nav-title">广州地铁人流量分析</div>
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
          <option value="week">按周</option>
          <option value="month">按月</option>
          <option value="quarter">按季度</option>
        </select>
      </div>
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
            <button
              @click="showLineChart = true"
              :class="{ active: showLineChart }"
            >
              折线图
            </button>
            <button
              @click="showLineChart = false"
              :class="{ active: !showLineChart }"
            >
              柱状图
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import * as echarts from 'echarts';

// 扩展后的站点数据，包含不同时间维度的流量数据
const stationData = {
  A: [
    {
      id: "ST101", label: "广州东站", line: 1, isTransfer: false,
      traffic_hour: 50000, traffic_day: 800000, traffic_week: 5600000, traffic_month: 24000000, traffic_quarter: 72000000
    },
    {
      id: "ST102", label: "体育中心", line: 1, isTransfer: false,
      traffic_hour: 45000, traffic_day: 720000, traffic_week: 5040000, traffic_month: 21600000, traffic_quarter: 64800000
    },
    {
      id: "ST103", label: "杨箕", line: 1, isTransfer: true,
      traffic_hour: 48000, traffic_day: 760000, traffic_week: 5320000, traffic_month: 22800000, traffic_quarter: 68400000
    },
    {
      id: "ST104", label: "东山口", line: 1,
      isTransfer: false,
      traffic_hour: 42000,
      traffic_day: 680000,
      traffic_week: 4760000,
      traffic_month: 20400000,
      traffic_quarter: 61200000
    },
    {
      id: "ST105",
      label: "烈士陵园",
      line: 1,
      isTransfer: false,
      traffic_hour: 38000,
      traffic_day: 620000,
      traffic_week: 4340000,
      traffic_month: 18600000,
      traffic_quarter: 55800000
    },
    {
      id: "ST106",
      label: "农讲所",
      line: 1,
      isTransfer: false,
      traffic_hour: 36000,
      traffic_day: 580000,
      traffic_week: 4060000,
      traffic_month: 17400000,
      traffic_quarter: 52200000
    },
    {
      id: "ST107",
      label: "公园前",
      line: 1,
      isTransfer: true,
      traffic_hour: 55000,
      traffic_day: 880000,
      traffic_week: 6160000,
      traffic_month: 26400000,
      traffic_quarter: 79200000
    },
    {
      id: "ST108",
      label: "西门口",
      line: 1,
      isTransfer: false,
      traffic_hour: 37000,
      traffic_day: 600000,
      traffic_week: 4200000,
      traffic_month: 18000000,
      traffic_quarter: 54000000
    },
    {
      id: "ST109",
      label: "陈家祠",
      line: 1,
      isTransfer: false,
      traffic_hour: 44000,
      traffic_day: 700000,
      traffic_week: 4900000,
      traffic_month: 21000000,
      traffic_quarter: 63000000
    },
    {
      id: "ST110",
      label: "长寿路",
      line: 1,
      isTransfer: false,
      traffic_hour: 40000,
      traffic_day: 650000,
      traffic_week: 4550000,
      traffic_month: 19500000,
      traffic_quarter: 58500000
    }
  ],
  B: [
    {
      id: "ST201",
      label: "嘉禾望岗",
      line: 2,
      isTransfer: true,
      traffic_hour: 42000,
      traffic_day: 680000,
      traffic_week: 4760000,
      traffic_month: 20400000,
      traffic_quarter: 61200000
    },
    {
      id: "ST202",
      label: "黄边",
      line: 2,
      isTransfer: false,
      traffic_hour: 32000,
      traffic_day: 520000,
      traffic_week: 3640000,
      traffic_month: 15600000,
      traffic_quarter: 46800000
    },
    {
      id: "ST203",
      label: "江夏",
      line: 2,
      isTransfer: false,
      traffic_hour: 34000,
      traffic_day: 550000,
      traffic_week: 3850000,
      traffic_month: 16500000,
      traffic_quarter: 49500000
    },
    {
      id: "ST204",
      label: "萧岗",
      line: 2,
      isTransfer: false,
      traffic_hour: 31000,
      traffic_day: 500000,
      traffic_week: 3500000,
      traffic_month: 15000000,
      traffic_quarter: 45000000
    },
    {
      id: "ST205",
      label: "白云公园",
      line: 2,
      isTransfer: false,
      traffic_hour: 36000,
      traffic_day: 580000,
      traffic_week: 4060000,
      traffic_month: 17400000,
      traffic_quarter: 52200000
    },
    {
      id: "ST206",
      label: "飞翔公园",
      line: 2,
      isTransfer: false,
      traffic_hour: 38000,
      traffic_day: 620000,
      traffic_week: 4340000,
      traffic_month: 18600000,
      traffic_quarter: 55800000
    },
    {
      id: "ST207",
      label: "三元里",
      line: 2,
      isTransfer: true,
      traffic_hour: 45000,
      traffic_day: 720000,
      traffic_week: 5040000,
      traffic_month: 21600000,
      traffic_quarter: 64800000
    },
    {
      id: "ST208",
      label: "广州火车站",
      line: 2,
      isTransfer: true,
      traffic_hour: 50000,
      traffic_day: 800000,
      traffic_week: 5600000,
      traffic_month: 24000000,
      traffic_quarter: 72000000
    },
    {
      id: "ST209",
      label: "越秀公园",
      line: 2,
      isTransfer: false,
      traffic_hour: 40000,
      traffic_day: 650000,
      traffic_week: 4550000,
      traffic_month: 19500000,
      traffic_quarter: 58500000
    },
    {
      id: "ST210",
      label: "纪念堂",
      line: 2,
      isTransfer: false,
      traffic_hour: 42000,
      traffic_day: 680000,
      traffic_week: 4760000,
      traffic_month: 20400000,
      traffic_quarter: 61200000
    }
  ],
  C: [
    {
      id: "ST301",
      label: "天河客运站",
      line: 3,
      isTransfer: true,
      traffic_hour: 48000,
      traffic_day: 760000,
      traffic_week: 5320000,
      traffic_month: 22800000,
      traffic_quarter: 68400000
    },
    {
      id: "ST302",
      label: "五山",
      line: 3,
      isTransfer: false,
      traffic_hour: 42000,
      traffic_day: 680000,
      traffic_week: 4760000,
      traffic_month: 20400000,
      traffic_quarter: 61200000
    },
    {
      id: "ST303",
      label: "华师",
      line: 3,
      isTransfer: false,
      traffic_hour: 44000,
      traffic_day: 700000,
      traffic_week: 4900000,
      traffic_month: 21000000,
      traffic_quarter: 63000000
    },
    {
      id: "ST304",
      label: "岗顶",
      line: 3,
      isTransfer: false,
      traffic_hour: 50000,
      traffic_day: 800000,
      traffic_week: 5600000,
      traffic_month: 24000000,
      traffic_quarter: 72000000
    },
    {
      id: "ST305",
      label: "石牌桥",
      line: 3,
      isTransfer: false,
      traffic_hour: 48000,
      traffic_day: 760000,
      traffic_week: 5320000,
      traffic_month: 22800000,
      traffic_quarter: 68400000
    },
    {
      id: "ST306",
      label: "体育西路",
      line: 3,
      isTransfer: true,
      traffic_hour: 60000,
      traffic_day: 950000,
      traffic_week: 6650000,
      traffic_month: 28500000,
      traffic_quarter: 85500000
    },
    {
      id: "ST307",
      label: "珠江新城",
      line: 3,
      isTransfer: true,
      traffic_hour: 58000,
      traffic_day: 920000,
      traffic_week: 6440000,
      traffic_month: 27600000,
      traffic_quarter: 82800000
    },
    {
      id: "ST308",
      label: "广州塔",
      line: 3,
      isTransfer: false,
      traffic_hour: 52000,
      traffic_day: 820000,
      traffic_week: 5740000,
      traffic_month: 24600000,
      traffic_quarter: 73800000
    },
    {
      id: "ST309",
      label: "客村",
      line: 3,
      isTransfer: true,
      traffic_hour: 50000,
      traffic_day: 800000,
      traffic_week: 5600000,
      traffic_month: 24000000,
      traffic_quarter: 72000000
    },
    {
      id: "ST310",
      label: "大塘",
      line: 3,
      isTransfer: false,
      traffic_hour: 44000,
      traffic_day: 700000,
      traffic_week: 4900000,
      traffic_month: 21000000,
      traffic_quarter: 63000000
    }
  ]
};

// 连接数据保持不变
const connectionData = {
  A: [
    {from: "ST101", to: "ST102", line: 1, distance: 1.2},
    {from: "ST102", to: "ST103", line: 1, distance: 1.5},
    {from: "ST103", to: "ST104", line: 1, distance: 1.1},
    {from: "ST104", to: "ST105", line: 1, distance: 0.9},
    {from: "ST105", to: "ST106", line: 1, distance: 1.0},
    {from: "ST106", to: "ST107", line: 1, distance: 1.3},
    {from: "ST107", to: "ST108", line: 1, distance: 0.8},
    {from: "ST108", to: "ST109", line: 1, distance: 1.1},
    {from: "ST109", to: "ST110", line: 1, distance: 0.9}
  ],
  B: [
    {from: "ST201", to: "ST202", line: 2, distance: 1.8},
    {from: "ST202", to: "ST203", line: 2, distance: 1.5},
    {from: "ST203", to: "ST204", line: 2, distance: 1.2},
    {from: "ST204", to: "ST205", line: 2, distance: 1.4},
    {from: "ST205", to: "ST206", line: 2, distance: 1.1},
    {from: "ST206", to: "ST207", line: 2, distance: 1.3},
    {from: "ST207", to: "ST208", line: 2, distance: 1.0},
    {from: "ST208", to: "ST209", line: 2, distance: 0.9},
    {from: "ST209", to: "ST210", line: 2, distance: 1.2}
  ],
  C: [
    {from: "ST301", to: "ST302", line: 3, distance: 1.5},
    {from: "ST302", to: "ST303", line: 3, distance: 1.2},
    {from: "ST303", to: "ST304", line: 3, distance: 1.0},
    {from: "ST304", to: "ST305", line: 3, distance: 0.8},
    {from: "ST305", to: "ST306", line: 3, distance: 1.1},
    {from: "ST306", to: "ST307", line: 3, distance: 1.3},
    {from: "ST307", to: "ST308", line: 3, distance: 1.6},
    {from: "ST308", to: "ST309", line: 3, distance: 1.8},
    {from: "ST309", to: "ST310", line: 3, distance: 1.4}
  ]
};

// 扩展后的流量数据，包含周和季度维度
const trafficData = {
  A: {
    hour: generateHourlyTraffic("A"),
    day: generateDailyTraffic("A"),
    week: generateWeeklyTraffic("A"),
    month: generateMonthlyTraffic("A"),
    quarter: generateQuarterlyTraffic("A")
  },
  B: {
    hour: generateHourlyTraffic("B"),
    day: generateDailyTraffic("B"),
    week: generateWeeklyTraffic("B"),
    month: generateMonthlyTraffic("B"),
    quarter: generateQuarterlyTraffic("B")
  },
  C: {
    hour: generateHourlyTraffic("C"),
    day: generateDailyTraffic("C"),
    week: generateWeeklyTraffic("C"),
    month: generateMonthlyTraffic("C"),
    quarter: generateQuarterlyTraffic("C")
  }
};

// 生成小时流量数据
function generateHourlyTraffic(line) {
  const data = [];
  for (let i = 0; i < 24; i++) {
    data.push({
      hour: i,
      traffic: Math.floor(50000 + Math.random() * 150000 * (i >= 7 && i <= 20 ? 2 : 1))
    });
  }
  return data;
}

// 生成日流量数据
function generateDailyTraffic(line) {
  const data = [];
  for (let i = 1; i <= 31; i++) {
    data.push({
      day: i,
      traffic: Math.floor(800000 + Math.random() * 1200000 * (i % 7 === 0 || i % 7 === 6 ? 1.5 : 1))
    });
  }
  return data;
}

// 生成周流量数据
function generateWeeklyTraffic(line) {
  const data = [];
  for (let i = 1; i <= 52; i++) {
    data.push({
      week: i,
      traffic: Math.floor(5600000 + Math.random() * 3000000 * (i % 52 === 0 || i % 52 === 51 ? 1.2 : 1))
    });
  }
  return data;
}

// 生成月流量数据
function generateMonthlyTraffic(line) {
  const data = [];
  for (let i = 1; i <= 12; i++) {
    data.push({
      month: i,
      traffic: Math.floor(24000000 + Math.random() * 10000000 * (i === 1 || i === 2 || i === 10 ? 1.2 : 1))
    });
  }
  return data;
}

// 生成季度流量数据
function generateQuarterlyTraffic(line) {
  const data = [];
  for (let i = 1; i <= 4; i++) {
    data.push({
      quarter: i,
      traffic: Math.floor(72000000 + Math.random() * 30000000 * (i === 1 || i === 4 ? 1.1 : 1))
    });
  }
  return data;
}

export default {
  data() {
    return {
      selectedGroup: 'A',
      selectedTime: 'hour',
      showLineChart: true,
      pieChart: null,
      lineBarChart: null,
      totalTraffic: 0,
      busiestStation: {label: ''},
      peakTime: 0,
      avgTraffic: 0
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
    this.initCharts();
    this.updateCharts();
  },
  methods: {
    initCharts() {
      this.pieChart = echarts.init(this.$refs.pieChart);
      this.lineBarChart = echarts.init(this.$refs.lineBarChart);

      window.addEventListener('resize', () => {
        this.pieChart.resize();
        this.lineBarChart.resize();
      });
    },
    updateCharts() {
      this.updatePieChart();
      this.updateLineBarChart();
      this.updateStats();
    },
    updatePieChart() {
      const currentStations = stationData[this.selectedGroup];
      const trafficField = `traffic_${this.selectedTime}`;

      const option = {
        title: {
          text: '各站点客流量占比',
          left: 'center'
        },
        tooltip: {
          trigger: 'item',
          formatter: '{a} <br/>{b}: {c} ({d}%)'
        },
        legend: {
          orient: 'vertical',
          left: 'left',
          data: currentStations.map(station => station.label)
        },
        series: [
          {
            name: '客流量',
            type: 'pie',
            radius: ['40%', '70%'],
            avoidLabelOverlap: false,
            itemStyle: {
              borderRadius: 10,
              borderColor: '#fff',
              borderWidth: 2
            },
            label: {
              show: false,
              position: 'center'
            },
            emphasis: {
              label: {
                show: true,
                fontSize: '18',
                fontWeight: 'bold'
              }
            },
            labelLine: {
              show: false
            },
            data: currentStations.map(station => ({
              value: station[trafficField],
              name: station.label
            }))
          }
        ]
      };
      this.pieChart.setOption(option);
    },
    updateLineBarChart() {
      const currentTraffic = trafficData[this.selectedGroup][this.selectedTime];
      const xAxisData = currentTraffic.map(item => item[this.selectedTime]);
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
    updateStats() {
      const currentStations = stationData[this.selectedGroup];
      const currentTraffic = trafficData[this.selectedGroup][this.selectedTime];
      const trafficField = `traffic_${this.selectedTime}`;

      // 计算总客流量
      this.totalTraffic = currentStations.reduce((sum, station) => sum + station[trafficField], 0);

      // 找出最繁忙站点
      this.busiestStation = currentStations.reduce((max, station) =>
          station[trafficField] > max[trafficField] ? station : max
      );

      // 计算平均流量
      const trafficValues = currentTraffic.map(item => item.traffic);
      this.avgTraffic = trafficValues.reduce((sum, val) => sum + val, 0) / trafficValues.length;

      // 找出高峰时段
      if (currentTraffic.length > 0) {
        const peakItem = currentTraffic.reduce((max, item) =>
            item.traffic > max.traffic ? item : max
        );
        this.peakTime = peakItem[this.selectedTime];
      } else {
        this.peakTime = 'N/A';
      }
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

.chart-area {
  display: flex;
  flex: 1;
  gap: 20px;
}

.pie-chart {
  flex: 1;
  min-height: 500px;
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
</style>