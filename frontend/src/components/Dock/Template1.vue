<template>
  <div class="template1-container">
    <h1>Template Page 1</h1>
    <div class="content">
      <div class="card">
        <h2>Information Card</h2>
        <p>This is a sample card with some information.</p>
        <div class="stats">
          <div class="stat-item">
            <span class="value">128</span>
            <span class="label">Items</span>
          </div>
          <div class="stat-item">
            <span class="value">24</span>
            <span class="label">Categories</span>
          </div>
        </div>
      </div>
      <div class="data-table">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in tableData" :key="item.id">
              <td>{{ item.id }}</td>
              <td>{{ item.name }}</td>
              <td>
                <span :class="['status', item.status]">{{ item.status }}</span>
              </td>
              <td>
                <button class="action-btn">View</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      tableData: [
        { id: 1, name: 'Item 1', status: 'active' },
        { id: 2, name: 'Item 2', status: 'inactive' },
        { id: 3, name: 'Item 3', status: 'pending' },
        { id: 4, name: 'Item 4', status: 'active' },
        { id: 5, name: 'Item 5', status: 'active' }
      ]
    }
  }
}
</script>

<style scoped>
.template1-container {
  padding: 20px;
  height: 100%;
}

.content {
  margin-top: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.card {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.stats {
  display: flex;
  gap: 20px;
  margin-top: 15px;
}

.stat-item {
  text-align: center;
}

.value {
  font-size: 24px;
  font-weight: bold;
  color: #42b983;
  display: block;
}

.label {
  font-size: 12px;
  color: #7f8c8d;
}

.data-table {
  background-color: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

table {
  width: 100%;
  border-collapse: collapse;
}

th, td {
  padding: 12px 15px;
  text-align: left;
  border-bottom: 1px solid #eee;
}

th {
  background-color: #f5f5f5;
  font-weight: 600;
}

.status {
  padding: 5px 10px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
  text-transform: capitalize;
}

.status.active {
  background-color: #e6f7e6;
  color: #4CAF50;
}

.status.inactive {
  background-color: #fff3e6;
  color: #FF9800;
}

.status.pending {
  background-color: #ffe6e6;
  color: #F44336;
}

.action-btn {
  padding: 5px 10px;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.action-btn:hover {
  background-color: #369f6b;
}
</style>