<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const isMenuOpen = ref(true)
const isMobile = ref(false)

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value
}

// 检测屏幕尺寸变化
const checkScreenSize = () => {
  isMobile.value = window.innerWidth < 768
  if (isMobile.value) {
    isMenuOpen.value = false
  } else {
    isMenuOpen.value = true
  }
}

// 监听屏幕尺寸变化
onMounted(() => {
  checkScreenSize()
  window.addEventListener('resize', checkScreenSize)
})

onUnmounted(() => {
  window.removeEventListener('resize', checkScreenSize)
})
</script>

<template>
  <div class="app-container">
    <!-- 移动端菜单按钮 -->
    <button 
      class="mobile-menu-toggle" 
      @click="toggleMenu" 
      v-if="isMobile"
    >
      {{ isMenuOpen ? '关闭菜单' : '打开菜单' }}
    </button>
    
    <!-- 侧边菜单 -->
    <aside 
      class="sidebar" 
      :class="{
        'sidebar-collapsed': !isMenuOpen || isMobile,
        'sidebar-mobile-open': isMenuOpen && isMobile
      }"
    >
      <div class="sidebar-header">
        <h2 class="sidebar-title">ComfyUI Batch</h2>
        <button class="menu-toggle" @click="toggleMenu" v-if="!isMobile">
          {{ isMenuOpen ? '收起' : '展开' }}
        </button>
      </div>
      <nav class="menu">
        <ul class="menu-list">
          <li class="menu-item" :class="{ 'active': route.path === '/' }">
            <router-link to="/" class="menu-link" @click="isMobile && (isMenuOpen = false)">
              <span class="menu-icon">📸</span>
              <span class="menu-text">批量生成</span>
            </router-link>
          </li>
          <li class="menu-item" :class="{ 'active': route.path === '/history' }">
            <router-link to="/history" class="menu-link" @click="isMobile && (isMenuOpen = false)">
              <span class="menu-icon">📋</span>
              <span class="menu-text">历史查询</span>
            </router-link>
          </li>
          <li class="menu-item" :class="{ 'active': route.path === '/config' }">
            <router-link to="/config" class="menu-link" @click="isMobile && (isMenuOpen = false)">
              <span class="menu-icon">⚙️</span>
              <span class="menu-text">配置管理</span>
            </router-link>
          </li>
        </ul>
      </nav>
    </aside>
    
    <!-- 主内容区域 -->
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<style>
/* 全局样式 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: Arial, sans-serif;
  background-color: #f0f2f5;
  margin: 0;
  padding: 0;
}

/* 应用容器 */
.app-container {
  display: flex;
  min-height: 100vh;
  background-color: #f0f2f5;
  position: relative;
}

/* 侧边栏样式 */
.sidebar {
  width: 250px;
  background-color: #2c3e50;
  color: white;
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 5px rgba(0, 0, 0, 0.1);
  z-index: 100;
}

/* 侧边栏收起样式 */
.sidebar.sidebar-collapsed {
  width: 60px;
}

/* 移动端侧边栏打开样式 */
.sidebar.sidebar-mobile-open {
  width: 250px;
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.3);
}

/* 侧边栏头部 */
.sidebar-header {
  padding: 20px;
  border-bottom: 1px solid #34495e;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.sidebar-title {
  font-size: 18px;
  font-weight: bold;
  white-space: nowrap;
}

.menu-toggle {
  background: none;
  border: none;
  color: white;
  cursor: pointer;
  padding: 8px;
  font-size: 12px;
  border-radius: 4px;
  background-color: rgba(255, 255, 255, 0.1);
  transition: background-color 0.3s;
}

.menu-toggle:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

/* 移动端菜单按钮 */
.mobile-menu-toggle {
  position: fixed;
  top: 10px;
  left: 10px;
  z-index: 200;
  background-color: #2c3e50;
  color: white;
  border: none;
  padding: 10px;
  border-radius: 4px;
  cursor: pointer;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
  font-size: 14px;
}

/* 菜单样式 */
.menu {
  flex: 1;
  overflow-y: auto;
  padding: 20px 0;
}

.menu-list {
  list-style: none;
  padding: 0;
}

.menu-item {
  margin: 0;
  padding: 0;
}

.menu-link {
  display: flex;
  align-items: center;
  padding: 12px 20px;
  color: white;
  text-decoration: none;
  transition: background-color 0.3s;
  white-space: nowrap;
}

.menu-link:hover {
  background-color: rgba(255, 255, 255, 0.1);
}

.menu-link.active {
  background-color: #3498db;
}

.menu-icon {
  margin-right: 12px;
  font-size: 18px;
}

.menu-text {
  font-size: 14px;
}

/* 主内容区域 */
.main-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: #f0f2f5;
  transition: margin-left 0.3s ease;
}

/* 适配侧边栏收起 */
.sidebar-collapsed .menu-text,
.sidebar-collapsed .sidebar-title {
  display: none;
}

.sidebar-collapsed .menu-link {
  padding: 12px;
  justify-content: center;
}

.sidebar-collapsed .menu-icon {
  margin-right: 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  /* 移动端样式 */
  .app-container {
    flex-direction: column;
  }
  
  .sidebar {
    position: fixed;
    top: 0;
    left: 0;
    height: 100vh;
    width: 250px;
    transform: translateX(-100%);
  }
  
  .sidebar.sidebar-mobile-open {
    transform: translateX(0);
  }
  
  .main-content {
    padding: 10px;
    margin-top: 50px;
  }
  
  /* 移动端适配的菜单按钮 */
  .mobile-menu-toggle {
    display: block;
  }
}

@media (max-width: 480px) {
  /* 小屏手机样式 */
  .main-content {
    padding: 5px;
  }
  
  .sidebar {
    width: 100%;
  }
}

@media (min-width: 769px) {
  /* 桌面端样式 */
  .mobile-menu-toggle {
    display: none;
  }
  
  .main-content {
    margin-left: 0;
  }
  
  .sidebar.sidebar-collapsed + .main-content {
    margin-left: 0;
  }
}
</style>
