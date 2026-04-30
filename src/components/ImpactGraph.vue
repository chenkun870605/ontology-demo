<template>
  <div ref="chartRef" :style="{ width: '100%', height: height + 'px' }"></div>
</template>

<script setup>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as echarts from 'echarts'

const props = defineProps({
  data: { type: Object, default: () => ({}) },
  height: { type: Number, default: 500 },
})

const chartRef = ref(null)
let chart = null

function buildTreeData(data) {
  if (!data || !data.source) return null

  return {
    name: data.source.name + '\n(' + data.source.id + ')',
    itemStyle: { color: '#409eff', borderColor: '#409eff' },
    label: { color: '#fff', backgroundColor: '#409eff', padding: [6, 10], borderRadius: 4, fontSize: 13, fontWeight: 'bold' },
    children: (data.impacts || []).map(sds => ({
      name: sds.target + '\n(' + sds.targetId + ')',
      itemStyle: { color: sds.severity === 'high' ? '#f56c6c' : sds.severity === 'medium' ? '#e6a23c' : '#909399' },
      label: {
        color: '#fff',
        backgroundColor: sds.severity === 'high' ? '#f56c6c' : sds.severity === 'medium' ? '#e6a23c' : '#c0c4cc',
        padding: [4, 8], borderRadius: 4, fontSize: 12,
      },
      children: (sds.children || []).map(sor => ({
        name: sor.target + '\n(' + sor.targetId + ')',
        itemStyle: { color: sor.severity === 'high' ? '#f56c6c' : sor.severity === 'medium' ? '#e6a23c' : '#909399' },
        label: {
          color: '#fff',
          backgroundColor: sor.severity === 'high' ? '#f56c6c' : sor.severity === 'medium' ? '#e6a23c' : '#c0c4cc',
          padding: [4, 8], borderRadius: 4, fontSize: 11,
        },
      })),
    })),
  }
}

function renderChart() {
  if (!chart || !props.data || !props.data.source) return

  const treeData = buildTreeData(props.data)
  if (!treeData) return

  chart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return params.name.replace('\n', '<br/>')
      },
    },
    series: [{
      type: 'tree',
      data: [treeData],
      left: '8%',
      right: '20%',
      top: '10%',
      bottom: '10%',
      orient: 'LR',
      symbol: 'roundRect',
      symbolSize: [1, 1],
      edgeShape: 'polyline',
      edgeForkPosition: '60%',
      initialTreeDepth: 3,
      lineStyle: {
        width: 2,
        color: '#c0c4cc',
        curveness: 0.5,
      },
      label: {
        position: 'inside',
        verticalAlign: 'middle',
        align: 'center',
        rich: {},
      },
      leaves: {
        label: {
          position: 'inside',
          verticalAlign: 'middle',
          align: 'center',
        },
      },
      expandAndCollapse: true,
      animationDuration: 550,
      animationDurationUpdate: 750,
    }],
  })
}

onMounted(() => {
  chart = echarts.init(chartRef.value)
  renderChart()
  window.addEventListener('resize', () => chart?.resize())
})

watch(() => props.data, () => {
  renderChart()
}, { deep: true })

onUnmounted(() => {
  chart?.dispose()
  window.removeEventListener('resize', () => chart?.resize())
})
</script>
