<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6">
        <div class="card">
          <div class="card-header">Prijava</div>
          <div class="card-body">
            <form @submit.prevent="login">
              <div class="mb-3">
                <label>Korisničko ime</label>
                <input v-model="username" type="text" class="form-control" required />
              </div>
              <div class="mb-3">
                <label>Lozinka</label>
                <input v-model="password" type="password" class="form-control" required />
              </div>
              <button type="submit" class="btn btn-primary w-100">Uloguj se</button>
            </form>
            <p v-if="error" class="text-danger mt-3">{{ error }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      username: '',
      password: '',
      error: ''
    };
  },
  methods: {
    async login() {
      try {
        const response = await axios.post('/login', {
          username: this.username,
          password: this.password
        });
        
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('role', response.data.role);
        
        alert("Uspešan login!");
        this.$router.push('/'); 
      } catch (err) {
        this.error = "Pogrešni podaci ili greška na serveru.";
      }
    }
  }
};
</script>