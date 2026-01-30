<template>
  <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
    <div class="container">
      <router-link class="navbar-brand" to="/">Shop 2025</router-link>
      <div class="navbar-nav ms-auto">
        
        <template v-if="!isLoggedIn">
          <router-link class="nav-link" to="/login">Login</router-link>
          <router-link class="nav-link" to="/register">Registracija</router-link>
        </template>

        <template v-else>
          <router-link class="nav-link text-warning" to="/profile">Profil</router-link>
          <router-link class="nav-link" to="/cart">Korpa</router-link>
          <router-link v-if="role === 'admin'" class="nav-link text-danger" to="/admin">Admin</router-link>
          <button class="btn nav-link" @click="logout">Logout</button>
        </template>

      </div>
    </div>
  </nav>
  <router-view />
</template>

<script>
export default {
  data() {
    return {
      role: '',
      isLoggedIn: false
    };
  },
  watch: {
    $route() {
      this.checkUserStatus();
    }
  },
  mounted() {
    this.checkUserStatus();
  },
  methods: {
    checkUserStatus() {
      this.role = localStorage.getItem('role') || '';
      this.isLoggedIn = !!localStorage.getItem('token');
    },
    logout() {
      localStorage.removeItem('token');
      localStorage.removeItem('role');
      this.isLoggedIn = false;
      this.role = '';
      this.$router.push('/login');
    }
  }
};
</script>