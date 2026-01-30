<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-8">
        <div class="card">
          <div class="card-header">Registracija</div>
          <div class="card-body">
            <form @submit.prevent="register">
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label>Korisničko ime</label>
                  <input v-model="form.username" type="text" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label>Email</label>
                  <input v-model="form.email" type="email" class="form-control" required />
                </div>
              </div>

              <div class="row">
                <div class="col-md-6 mb-3">
                  <label>Lozinka</label>
                  <input v-model="form.password" type="password" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label>Godina Rođenja</label>
                  <input v-model="form.birth_year" type="number" class="form-control" />
                </div>
              </div>

              <div class="mb-3">
                <label>Vrsta Korisnika</label>
                <select v-model="form.role" class="form-select">
                  <option value="kupac">Kupac</option>
                  <option value="prodavac">Prodavac</option>
                </select>
              </div>

              <button type="submit" class="btn btn-success w-100">Registruj se</button>
            </form>
            <p v-if="message" class="mt-3" :class="{'text-success': success, 'text-danger': !success}">
              {{ message }}
            </p>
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
      form: {
        username: '',
        password: '',
        email: '',
        birth_year: '',
        role: 'kupac',
        profile_pic: ''
      },
      message: '',
      success: false
    };
  },
  methods: {
    async register() {
      try {
        await axios.post('/register', this.form);
        this.message = "Uspešna registracija! Sada se možete ulogovati.";
        this.success = true;
      } catch (err) {
        this.message = "Greška: " + (err.response?.data?.msg || "Server error");
        this.success = false;
      }
    }
  }
};
</script>