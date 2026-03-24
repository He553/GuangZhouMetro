<!-- metro.vue -->
<template>
  <div class="metro-app">
    <!-- 顶部导航栏 -->
      <header class="metro-header bg-gray-800 text-white py-4">
          <div class="header-content container mx-auto flex justify-between items-center">
              <h1 class="flex items-center text-2xl font-bold">
                  <i class="fas fa-subway mr-2"></i> 广州地铁线路实时预览
              </h1>
              <div class="header-controls flex space-x-4">
                  <button @click="toggleLegend" class="control-btn bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-md flex items-center">
                      <i class="fas fa-layer-group mr-2"></i> 图例
                  </button>
                  <button @click="resetView" class="control-btn bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-md flex items-center">
                      <i class="fas fa-expand mr-2"></i> 重置视图
                  </button>

                  <!--
                  <button @click="goBack" class="control-btn bg-gray-700 hover:bg-gray-600 text-white px-4 py-2 rounded-md flex items-center">
                      <i class="fas fa-arrow-left mr-2"></i> 返回
                  </button>   -->
              </div>
          </div>
      </header>

    <!-- 主内容区 -->
    <main class="metro-main">
      <!-- 图例面板 -->
      <transition name='legend-slide'>
          <div v-if="showLegend" class="legend-panel">
            <h3><i class="fas fa-info-circle"></i> 图例说明</h3>

            <div class="legend-item" v-for="(line, index) in metroLines" :key="index">
              <div class="legend-color" :style="{backgroundColor: line.color}"></div>
              <span>{{ line.name }}号线</span>
            </div>

            <div class="legend-item">
              <div class="legend-color" :style="{backgroundColor: '#FF0000'}"></div>
              <span>超负荷站点</span>
            </div>

            <div class="legend-item">
              <div class="legend-color" style="background-color: #A1ACB4"></div>
              <span>数据缺失站点</span>
            </div>
            <div class="traffic-legend">
              <p><i class="fas fa-users"></i> 颜色深浅表示拥挤程度</p>
            </div>
          </div>
      </transition>

      <!-- 地铁网络图容器 -->
      <div ref="network" class="network-container"></div>
    </main>

    <!-- 底部状态栏 -->
    <footer class="metro-footer">
      <div class="footer-content flex justify-between items-center">
        <span v-if="hoveredStation">当前站点: {{ hoveredStation.label }} - 人流量: {{ getTrafficValue(hoveredStation.id) || '未知' }}</span>
        <span v-else>鼠标悬停站点查看详情</span>
        <div class="time-controls">
          <button @click="refreshTime" class="refresh-btn" title="刷新时间">
            <i class="fas fa-sync-alt"></i>
          </button>
          <span>模拟时间： </span>
          <span>{{ formatTime }}</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script>
import { DataSet } from 'vis-data'
import { Network } from 'vis-network'
import axios from "axios";

export default {
  name: 'GuangzhouMetro',
  data() {
    return {
      showLegend: true, // 是否显示图例
      hoveredStation: null, // 当前悬停的站点
      metroLines: [
        { id: 1, name: '1', color: '#F3D03E' }, // 黄色
        { id: 2, name: '2', color: '#0065B3' }, // 蓝色
        { id: 3, name: '3', color: '#ED9B33' }, // 橙色
      ],

      simulatedTIme: null,   // 模拟生成时间变量
      formatTime: null,

      // 模拟的广州地铁数据（添加isTransfer标识换乘站）
      metroStations: [], // 初始化为空数组，将从API获取数据
      metroConnections: [], // 初始化为空数组，将从API获取数据

      metroTraffic: [],
    }
  },      //this指向的是这里创建的实例？？？
  created() {
    this.simulatedTime = this.generateSimulatedTime();
    this.formatTime = this.formattedTime()
  },
  async mounted() {
    // 在body中添加工具提示容器，以达到显示小提示框的效果
    this.tooltip = document.createElement('div')
    this.tooltip.className = 'custom-tooltip'
    document.body.appendChild(this.tooltip)

    try {
      // 并行获取站点和连接数据
      const [stationsResponse, connectionsResponse] = await Promise.all([
        axios.get('http://127.0.0.1:5000/metro/stations'),     // '/api' 代理发送至 http://127.0.0.1:5000/metro/connections
        axios.get('http://127.0.0.1:5000/metro/connections')
      ])

      // 将获取的数据赋值给对应的data属性
      // response组织形式类似json，它的data键值才是后端组织返回的数
      this.metroStations = stationsResponse.data.datas
      this.metroConnections = connectionsResponse.data.datas


      console.log('完整stations响应:', stationsResponse);
      console.log('完整connections响应:', connectionsResponse);



      const trafficResponse = await axios.post('http://127.0.0.1:5000/traffic/hour/all',{
          year: 2000 + parseInt(this.simulatedTime.year, 10),
          month: parseInt(this.simulatedTime.month, 10),
          day: parseInt(this.simulatedTime.day, 10),
          hour: parseInt(this.simulatedTime.hour, 10)
        });
      this.metroTraffic = trafficResponse.data.data;

      // 数据获取成功后初始化网络图
      this.initNetwork()
    } catch (error) {
      console.error('获取地铁数据失败:', error)
      // 可以在这里添加错误处理，比如显示错误提示
    }
  },
  methods: {
    // 初始化地铁网络图
    // this的定义关联实例
    initNetwork() {
      // 创建节点数据集 - 将地铁站数据转换为vis.js可识别的节点格式
      const nodes = new DataSet(
          // 遍历所有地铁站数据
          this.metroStations.map(station => {
            // 从metroTraffic获取id对应的人流量数据
            const trafficData = this.metroTraffic.find(t => t.id === station.id);
            const traffic = trafficData ? trafficData.traffic : 0;

            // trafficRatio范围控制在0-1之间
            const trafficRatio = traffic ? Math.min(traffic / 100000, 1) : 0.5;

            // 查找该站点所属的线路信息
            const line = this.metroLines.find(l => l.name === station.line)
            // 获取线路颜色，如果没有找到则使用黑色作为默认
            let color = line ? line.color : '#000000'
            if (traffic === 0) {
              color = '#A1ACB4'
            } else if (traffic > 90000) {
              color = '#FF0000'
            }

            /* ============== 换乘站特殊处理开始 ============== */
            // 获取当前站点是否为换乘站的标识
            const isTransfer = station.isTransfer

            // 设置节点形状：换乘站用星形，普通站用圆形
            const nodeShape = isTransfer ? 'star' : 'dot'

            // 设置缩放系数来根据人流量调整节点大小
            // const baseSize = station.isTransfer ? 20 : 12 // 换乘站基础大小更大
            const baseSize = 0
            const sizeScale = 60 // 放大系数，可根据需要调整
            const nodeSize = baseSize + (trafficRatio * sizeScale)

            console.log(station.label)
            console.log(trafficRatio)
            console.log(nodeSize)

            // 设置边框宽度：换乘站3px，普通站2px
            // const borderWidth = isTransfer ? 3 : 2

            // 如果是换乘站，获取多线路混合颜色（用于特殊显示）
            const multiLineColor = isTransfer ?
                this.getMultiLineColor(station.id) : // 调用自定义方法获取多线路颜色
                null
            /* ============== 换乘站特殊处理结束 ============== */

            // 返回节点配置对象
            return {
              id: station.id,          // 节点唯一ID
              label: station.label,    // 节点显示文本

              x: station.x,
              y: station.y,      // 固定坐标点

              color: {                // 颜色配置
                background: color, // 节点中心的填充色（根据人流量调整），大小由size决定
                border: color,        // 节点中心外缘的边框色（线路标准色）
                highlight: {          // 高亮状态颜色
                  background: color,
                  border: this.adjustColorShade(color, 0.8)
                },
                hover: {              // 悬停状态颜色
                  background: this.adjustColorShade(color, 0.8),
                  border: this.adjustColorShade(color, 0.8)
                }
              },
              // borderWidth: borderWidth,      // 边框宽度（换乘站更粗）
              borderWidthSelected: 5,        // 选中状态边框宽度
              shape: nodeShape,              // 节点形状（换乘站星形）
              size: nodeSize,                // 节点大小（换乘站更大）
              font: {                        // 文字样式
                size: isTransfer ? 14 : 12   // 换乘站文字更大
              },
              // 自定义属性
              isTransfer: isTransfer,        // 标记是否为换乘站
              line: station.line,            // 所属线路
              traffic: station.traffic,      // 人流量数据

              shadow: { // 节点阴影效果配置
                enabled: true,
                color: 'rgba(0,0,0,0.3)',
                size: 10,
                x: 2,
                y: 2
              },

              // ============================
              // 悬停提示框内容（使用自定义方法生成），系统内置监测它，监测到这显示
              // title: this.generateNodeTitle(station),
              // ============================
            }
          })
      )

      // 创建边数据集 - 将地铁连接数据转换为vis.js可识别的边格式
      const edges = new DataSet(
          // 遍历所有连接关系
          // 遍历操作,connection指代当前边（连接）
          this.metroConnections.map(connection => {
            // 查找连接线所属的线路
            const line = this.metroLines.find(l => l.name === connection.line)
            // 获取线路颜色，换乘线(line=0)使用灰色
            const color = line ? line.color : '#888888'

            // 假设1公里对应100像素，最小长度为50
            const length = Math.max(connection.distance * 100, 0)

            // 返回边配置对象
            return {
              from: connection.from,    // 起点站ID
              to: connection.to,        // 终点站ID
              color: color,             // 线条颜色
              width: 3,                 // 线条宽度

              /*
              smooth: {                 // 线条平滑设置
                type: 'curvedCW',       // 顺时针曲线
                roundness: 0.2          // 曲率
              },*/
              smooth: false,    // 禁用曲线
              shadow: {     // 设置边阴影效果
                enabled: true,
                color: '#1d8bd7',
                alpha: 0.6,
                size: 10,
                x: 1,
                y: 1
              },

              // 如果是换乘连接线(line=0)添加虚线效果
              dashes: connection.line === 0,

              // 箭头设置
              arrows: {
                to: {
                  enabled: connection.line
                }
              },

              length: length,
              title: `${connection.distance}公里`
            }
          })
      )

      // 网络图数据集合
      const data = {
        nodes: nodes, // 节点数据集
        edges: edges  // 边数据集
      }

      // 网络图配置选项
      const options = {
        nodes: {
          borderWidth: 5,   // 设置边框大小 -->为什么不直接在nodes的设置中设定
          shapeProperties: {
            useBorderWithImage: false, // 允许形状使用边框

          }
        },
        edges: {
          selectionWidth: 2 // 选中边时的宽度
        },
        physics: {          // 物理引擎配置
          enabled: false,    // 启用物理效果
          solver: 'repulsion', // 使用斥力模型
          repulsion: {      // 斥力参数
            nodeDistance: 150,  // 节点间理想距离
            centralGravity: 0.1 // 中心引力强度
          },
          stabilization: {  // 布局稳定设置
            enabled: true,  // 启用稳定化
            iterations: 1000, // 迭代次数
            updateInterval: 25 // 更新间隔
          }
        },
        interaction: {      // 交互设置
          hover: true,      // 启用悬停效果
          tooltipDelay: 200, // 提示框延迟
          zoomView: true,   // 允许缩放
          dragView: true    // 允许拖拽视图
        }
      }

      // 初始化网络图，参数依次为DOM容器（通过ref获取）、数据对象、配置选项
      this.network = new Network(this.$refs.network, data, options)

      // 自动聚焦
      this.network.moveTo({
        position: {x: 0, y: 0}, // 目标位置
        scale: 0.8, // 缩放级别
        animation: {
          duration: 1000, // 动画时长(ms)
          easingFunction: 'easeInOutQuad' // 缓动函数
        }
      })

      // ============== 事件监听设置 ==============
      // ！！！ 存在问题：视图界面放大到一定程度时，再次点击会定位会偏移。但放大程度不大时定位较为精准
      this.network.on("doubleClick", (params) => {
        if (params.nodes.length > 0) {    // 检侧是否双击的是节点
          const nodeId = params.nodes[0];   // 获取双击节点ID

          // 获取该节点在当前视图中的坐标位置
          const nodePosition = this.network.getPositions([nodeId])[nodeId];
          const currentScale = this.network.getScale();   // 获取当前缩放级别

          // 缩放限制检查
          const MAX_SCALE = 2.0
          const shouldZoom = currentScale < MAX_SCALE

          // 动画参数配置
          const animationOptions = {
            position: { // 目标位置（节点居中）
              x: nodePosition.x * 1 + window.innerWidth / 1.5,
              y: nodePosition.y * 1 + window.innerHeight / 1.5
            },
            scale: shouldZoom ? currentScale * 1.5 : currentScale, // 放大1.5倍
            animation: {
              duration: 800,          // 动画时长(ms)
              easingFunction: 'easeInOutQuad' // 缓动函数
            }
          }

          this.network.moveTo(animationOptions);

          // 可选：高亮被双击的节点
          this.network.selectNodes([nodeId]);
          this.hoveredStation = nodes.get(nodeId);
        }
      })    // 外主体

      // 监听节点的鼠标悬停事件
      // 当用户将鼠标悬停在网络图中的某个节点上时触发
      this.network.on('hoverNode', (params) => {
        // params.node 获取当前悬停的节点ID
        const nodeId = params.node

        // 在metroStations数据中查找与节点ID匹配的地铁站数据
        // find()方法返回第一个满足条件的元素，如果没有则返回undefined
        const station = this.metroStations.find(s => s.id === nodeId)

        // 调用显示自定义工具提示的方法
        // 传入两个参数：
        // 1. station - 找到的地铁站数据对象
        // 2. params.pointer.DOM - 鼠标指针在当前DOM中的坐标位置
        this.showCustomTooltip(station, params.pointer.DOM)
      })

      // 监听节点的鼠标离开事件
      // 当用户将鼠标从节点上移开时触发
      this.network.on('blurNode', () => {
        // 调用隐藏工具提示的方法
        // 不需要参数，直接隐藏当前显示的工具提示
        this.hideCustomTooltip()
      })

      // 拖拽结束事件
      this.network.on("dragEnd", () => {
        // 获取当前视图位置和缩放级别
        const viewPosition = this.network.getViewPosition()
        const scale = this.network.getScale()
        // 这里可以添加边界检查逻辑
        // 如果超出边界，可以调用 this.network.moveTo() 调整位置
      })


      // 可选：绘制完成后添加换乘站特效
      /*this.network.on("afterDrawing", (ctx) => {
          // 检查是否需要高亮换乘站
          if (!this.highlightTransfers) return

          // 获取所有换乘站节点
          const transferNodes = nodes.get({
            filter: node => node.isTransfer
          })

          // 为每个换乘站添加外发光效果
          transferNodes.forEach(node => {
            // 获取节点在画布上的位置
            const nodePos = this.network.getPositions([node.id])
            // 设置发光效果参数
            ctx.shadowColor = 'rgba(255,215,0,0.8)' // 黄金色发光
            ctx.shadowBlur = 15                     // 模糊半径
            // 绘制发光圆形
            ctx.beginPath()
            ctx.arc(
              nodePos[node.id].x, // 圆心x坐标
              nodePos[node.id].y, // 圆心y坐标
              30,                // 半径
              0,                 // 起始角度
              2 * Math.PI        // 结束角度
            )
            ctx.fillStyle = 'transparent' // 透明填充
            ctx.fill()
          })
        }) */
    },

    /* ============== 辅助方法 ============== */
    // 底部状态栏提示文字
    getTrafficValue(stationId) {
      const trafficData = this.metroTraffic.find(t => t.id === stationId);
      return trafficData ? trafficData.traffic : null;
    },


    // 生成节点悬停提示内容，文本版
    generateNodeTitle(station) {
      const tra = this.metroTraffic.find(s => s.id === station.id)
      // 基础信息：站点名称+人流量
      let title = `站点: ${station.label} 人流量: ${tra || '未知'}`
      // 如果是换乘站，添加换乘标识
      if (station.isTransfer) {
        title += "🚇 换乘站"
      }
      return title
    },

    // 纯JS实现颜色混合方法
    generateGradientColor(colors, mode = 'average') {
      if (colors.length === 1) return colors[0]

      // 将HEX颜色转换为RGB数组
      const rgbArray = colors.map(hex => {
        const r = parseInt(hex.slice(1, 3), 16)
        const g = parseInt(hex.slice(3, 5), 16)
        const b = parseInt(hex.slice(5, 7), 16)
        return [r, g, b]
      })

      // 根据模式计算混合结果
      let resultRgb = [0, 0, 0]
      switch (mode) {
        case 'average': // 算术平均
          resultRgb = [
            Math.round(rgbArray.reduce((sum, c) => sum + c[0], 0) / rgbArray.length),
            Math.round(rgbArray.reduce((sum, c) => sum + c[1], 0) / rgbArray.length),
            Math.round(rgbArray.reduce((sum, c) => sum + c[2], 0) / rgbArray.length)
          ]
          break

        case 'lighten': // 取各通道最大值（变亮）
          resultRgb = [
            Math.max(...rgbArray.map(c => c[0])),
            Math.max(...rgbArray.map(c => c[1])),
            Math.max(...rgbArray.map(c => c[2]))
          ]
          break

        case 'darken': // 取各通道最小值（变暗）
          resultRgb = [
            Math.min(...rgbArray.map(c => c[0])),
            Math.min(...rgbArray.map(c => c[1])),
            Math.min(...rgbArray.map(c => c[2]))
          ]
          break
      }

      // 转回HEX格式
      const toHex = n => n.toString(16).padStart(2, '0')
      return `#${toHex(resultRgb[0])}${toHex(resultRgb[1])}${toHex(resultRgb[2])}`
    },

    // 获取换乘站的多线路混合颜色
    getMultiLineColor(stationId) {
      // 使用Set存储所有关联线路ID（自动去重）
      const connectedLines = new Set()

      // 遍历所有连接关系，查找与当前站点相关的线路
      this.metroConnections.forEach(conn => {
        if (conn.from === stationId || conn.to === stationId) {
          if (conn.line !== 0) { // 排除换乘连接线(line=0)
            connectedLines.add(conn.line)
          }
        }
      })

      // 如果关联多条线路，生成混合颜色
      if (connectedLines.size > 1) {
        // 获取所有线路的颜色
        const colors = Array.from(connectedLines)
            .map(lineId => this.metroLines.find(l => l.id === lineId)?.color || '#CCC')
        // 调用颜色混合方法
        return this.generateGradientColor(colors)
      }
      return null
    },

    // 调整颜色深浅
    adjustColorShade(hexColor, ratio) {
      // 将十六进制颜色转换为RGB
      const r = parseInt(hexColor.substr(1, 2), 16)
      const g = parseInt(hexColor.substr(3, 2), 16)
      const b = parseInt(hexColor.substr(5, 2), 16)

      // 根据比例调整颜色
      const adjustedR = Math.floor(r * ratio)
      const adjustedG = Math.floor(g * ratio)
      const adjustedB = Math.floor(b * ratio)

      // 转回十六进制
      return `#${adjustedR.toString(16).padStart(2, '0')}${adjustedG.toString(16).padStart(2, '0')}${adjustedB.toString(16).padStart(2, '0')}`
    },

    // 切换图例显示
    toggleLegend() {
      this.showLegend = !this.showLegend
    },

    // 重置视图
    resetView() {
      // 所要定位到的特定区域的最大与最小坐标
      const min = {x: 0, y: 0}
      const max = {x: 100, y: 100}

      this.network.fit({
        min: min,
        max: max,
        animation: {
          duration: 1000,
          easingFunction: 'easeInOutQuad'
        }
      })
    },

    // 刷新模拟时间
    refreshTime() {
          // 1. 生成新的模拟时间
          this.simulatedTime = this.generateSimulatedTime();
          this.formatTime = this.formattedTime();

          // 2. 销毁现有的网络图实例
          if (this.network) {
            this.network.destroy();
            this.network = null;
          }

          // 3. 重新获取数据并初始化网络图
          this.refreshDataAndInitNetwork();
        },

        // 新增方法：重新获取数据并初始化网络图
        async refreshDataAndInitNetwork() {
          try {
            // 并行获取站点和连接数据
            const [stationsResponse, connectionsResponse] = await Promise.all([
              axios.get('http://127.0.0.1:5000/metro/stations'),
              axios.get('http://127.0.0.1:5000/metro/connections')
            ]);

            // 更新数据
            this.metroStations = stationsResponse.data.datas;
            this.metroConnections = connectionsResponse.data.datas;

            // 获取新的人流量数据
            const trafficResponse = await axios.post('http://127.0.0.1:5000/traffic/hour/all', {
              year: 2000 + parseInt(this.simulatedTime.year, 10),
              month: parseInt(this.simulatedTime.month, 10),
              day: parseInt(this.simulatedTime.day, 10),
              hour: parseInt(this.simulatedTime.hour, 10)
            });
            this.metroTraffic = trafficResponse.data.data;

            // 重新初始化网络图
            this.initNetwork();
          } catch (error) {
            console.error('刷新数据失败:', error);
            // 可以在这里添加错误处理，比如显示错误提示
          }
        },

    // 返回上一页
    goBack() {
      window.location.href = '/src/pages/user/index.html'
    },

    /**
     * 显示自定义的工具提示（小页面）
     * @param {Object} station - 当前悬停的站点对象
     * @param {Object} mousePosition - 鼠标的位置，包含 x 和 y 坐标
     */
    showCustomTooltip(station, mousePosition) {
      if (!station) return;

      const line = this.metroLines.find(l => l.id === station.line);
      const lineColor = line ? line.color : '#000000';

      const trafficData = this.metroTraffic.find(t => t.id === station.id);
      const trafficValue = trafficData ? trafficData.traffic : 0;

      // 根据人流量区间决定显示图片数量
      let imageCount = 0;
      if (trafficValue > 80000) imageCount = 5;
      else if (trafficValue > 60000) imageCount = 4;
      else if (trafficValue > 40000) imageCount = 3;
      else if (trafficValue > 20000) imageCount = 2;
      else if (trafficValue > 0) imageCount = 1;

      // 生成图片HTML
      let imagesHtml = '';
      for (let i = 0; i < imageCount; i++) {
        // 使用 new URL() 动态导入图片
        const imagePath = new URL(
            `../../assets/png/person-${i + 1}.png`,
            import.meta.url
        ).href;

        imagesHtml += `
            <img src="${imagePath}"
                 class="traffic-image"
                 alt="人流量级别${i + 1}"
                 loading="lazy"
                 width="32"
                 height="32"
                 draggable="false" />
          `;
      }

      // 设置工具提示的HTML内容
      this.tooltip.innerHTML = `
          <div class="traffic-visualization">
            <div class="traffic-images">${imagesHtml}</div>
            <div class="traffic-info">
              <span class="station-name">${station.label}</span>
              <span class="traffic-value">${trafficValue}人</span>
            </div>
          </div>
        `;

      // 设置工具提示位置（鼠标右上方）
      const tooltipWidth = 240;
      const tooltipHeight = 15;
      this.tooltip.style.display = 'block';
      this.tooltip.style.left = `${mousePosition.x + 20}px`;
      this.tooltip.style.top = `${mousePosition.y - tooltipHeight - 20}px`;

      // 设置背景色
      const r = parseInt(lineColor.slice(1, 3), 16);
      const g = parseInt(lineColor.slice(3, 5), 16);
      const b = parseInt(lineColor.slice(5, 7), 16);
      this.tooltip.style.backgroundColor = `rgba(${r}, ${g}, ${b}, 0.3)`;

      this.hoveredStation = station;
    },

    hideCustomTooltip() {
      this.tooltip.style.display = 'none'
      this.hoveredStation = null
    },

    // 生成模拟时间
    generateSimulatedTime() {
    const startDate = new Date('2025-01-01');
    const endDate = new Date('2025-12-31');
    const randomTime = new Date(startDate.getTime() + Math.random() * (endDate.getTime() - startDate.getTime()));

    // 生成 6 到 23 之间的随机小时数
    const randomHour = Math.floor(Math.random() * (23 - 6 + 1)) + 6;

    const year = randomTime.getFullYear().toString().slice(-2);
    const month = String(randomTime.getMonth() + 1).padStart(2, '0');
    const day = String(randomTime.getDate()).padStart(2, '0');
    const hour = String(randomHour).padStart(2, '0');

    return {
        year: year,
        month: month,
        day: day,
        hour: hour
      };
    },

    formattedTime() {       // 当this.simulatedTime的值变动时，自动调用formattedTime计算结果
      if (this.simulatedTime) {
        return `${this.simulatedTime.year} 年 ${this.simulatedTime.month} 月 ${this.simulatedTime.day} 日 ${this.simulatedTime.hour} 时`;
      }
      return '';
    }
  },


}
</script>

<style scoped>
/* ==================== 主应用布局 ==================== */
/* 整个地铁应用的根容器 */
.metro-app {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background-color: #f5f5f5;
  font-family: 'Arial', sans-serif;
}
/* ==================== 头部样式 ==================== */
/* 顶部导航栏容器 */
.metro-header {
  background-color: #2c3e50;
  color: white;
  padding: 0.8rem 1rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

/* 头部的内部内容容器 */
.metro-header {
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  color: white;
  padding: 0.8rem 1rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

/* 头部的主标题 */
.metro-header h1 {
  margin: 0;
  font-size: 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* ==================== 控制按钮 ==================== */
/* 头部所有控制按钮的样式 */
.control-btn {
  background-color: #3498db;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  margin-left: 0.5rem;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.3rem;
  transition: background-color 0.3s;
}

/* 控制按钮的悬停状态 */
.control-btn:hover {
  background-color: #2980b9;
}

/* ==================== 主要内容区域 ==================== */
/* 主要内容容器 */
.metro-main {
  flex: 1;
  display: flex;
  position: relative;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  padding: 1rem;
  overflow: hidden;
}

/* ==================== 网络图容器 ==================== */
.network-container {
  width: 100%;
  height: 100%;
  background-color: rgba(255, 255, 255, 0.7); /* 添加透明度让背景可见 */
  border-radius: 8px;
  box-shadow: 0 2px 15px rgba(0, 0, 0, 0.1);
  position: relative;
  min-height: 600px;
  overflow: hidden;
  /* 添加背景图片定位 */
  background-image: url('@/assets/png/地铁网络背景图.png'); /* 替换为你的图片URL */
  background-size: cover;
  background-position: center;
  background-blend-mode: overlay; /* 混合模式让背景与内容融合 */
}
/* ==================== 图例面板 ==================== */
/* 显示地铁线路颜色和图例的面板 */
.legend-panel {
  position: absolute;
  top: 1rem;
  right: 1rem;
  background-color: white;
  padding: 1rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  z-index: 10;
  max-width: 200px;
}

/* 图例面板标题 */
.legend-panel h3 {
  margin-top: 0;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

/* 单个图例项（颜色 + 文本） */
.legend-item {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}

/* 图例项中的颜色圆圈 */
.legend-color {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  margin-right: 0.5rem;
  border: 1px solid #ddd;
}

/* 交通图例部分 */
.traffic-legend {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #eee;
  font-size: 0.9rem;
}

/* ==================== 图例面板动画 ==================== */
/* 定义图例滑入滑出动画 */
.legend-slide-enter-active,
.legend-slide-leave-active {
  transition: all 0.3s ease;
  transform-origin: top right;
}

/* 进入前和离开后的状态 */
.legend-slide-enter-from,
.legend-slide-leave-to {
  opacity: 0;
  transform: scale(0.8) translateX(20px);
}

/* 进入后和离开前的状态 */
.legend-slide-enter-to,
.legend-slide-leave-from {
  opacity: 1;
  transform: scale(1) translateX(0);
}

/* ==================== 页脚样式 ==================== */
/* 底部状态栏容器 */
.metro-footer {
  background-color: #2c3e50;
  color: white;
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}

/* 页脚的内部内容容器 */
.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
  display: flex; /* 新增：使用 flex 布局 */
  justify-content: space-between; /* 新增：让内容左右分布 */
  align-items: center; /* 新增：垂直居中 */
}

/* 刷新按钮样式 */
.refresh-btn {
  background: none;
  border: none;
  color: white;
  cursor: pointer;
  padding: 0.25rem 0.5rem;
  margin-right: 0.5rem;
  transition: transform 0.3s ease;
}

.refresh-btn:hover {
  transform: rotate(180deg);
}

/* 时间控制容器 */
.time-controls {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
</style>

<style>
/* ==================== 全局 Vis.js 样式 ==================== */
/* 全局Vis.js网络图样式 */
.vis-tooltip {
  position: absolute;
  visibility: hidden;
  padding: 8px;
  background-color: rgba(0, 0, 0, 0.7);
  color: white;
  border-radius: 4px;
  font-size: 12px;
  pointer-events: none;
  z-index: 1000;
}

/* 主要网络可视化容器 */
.vis-network {
  /* 关键修改：设置网络图的最小尺寸大于容器 */
  min-width: 2000px;
  min-height: 1200px;
  /* 确保网络图可以超出容器 */
  overflow: visible;
  /* 背景色 */
  background-color: transparent;
}

/*继承自前面的选择器*/
.network-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: inherit;
  background-size: cover;
  background-position: center;
  filter: blur(8px); /* 模糊程度，可根据需要调整 */
  z-index: -1; /* 确保模糊层在内容下方 */
  opacity: 0.8; /* 调整模糊层的透明度 */
}

/* 鼠标悬停节点提示框*/
/* 主样式 */
.custom-tooltip {
  position: absolute;
  width: 240px; /* 更宽的横向空间 */
  height: 80px; /* 更矮的高度 */
  background: rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.2);
  padding: 12px;
  display: none;
  z-index: 1000;
  pointer-events: none;
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255,255,255,0.2);
}

/* 人流量可视化容器 */
.traffic-visualization {
  display: flex;
  flex-direction: column;
  height: 100%;
  gap: 8px;
}

/* 图片容器 - 横向排列 */
.traffic-images {
  display: flex;
  justify-content: space-around; /* 均匀分布图片 */
  align-items: center;
  flex-grow: 1;
  padding: 0 8px;
}

/* 人流量图片 */
.traffic-image {
  width: 32px; /* 稍大的图片 */
  height: auto;
  object-fit: contain;
  filter: drop-shadow(0 2px 4px rgba(0,0,0,0.2));
}

/* 信息区域 - 去掉单独背景 */
.traffic-info {
  text-align: center;
  display: flex;
  justify-content: space-between;
  padding: 0 8px;
}

.station-name {
  font-size: 14px;
  font-weight: bold;
  color: #333;
}

.traffic-value {
  font-size: 14px;
  color: #555;
}

/* 信息区域旧版 */
/*
.traffic-info {
  text-align: center;
  padding: 8px;
  background: rgba(255,255,255,0.5);
  border-radius: 8px;
  backdrop-filter: blur(5px);
}*/
</style>