<template>
  <div class="container mt-5">
    <div class="card mb-4">
      <div class="card-header bg-primary text-white"><h3>Moj Profil</h3></div>
      <div class="card-body" v-if="user">
        <div class="row">
          <div class="col-md-4 text-center">
            <img :src="user.profile_pic || 'https://via.placeholder.com/150'" class="img-fluid rounded-circle mb-3" style="max-width: 150px;">
            <h4>{{ user.username }}</h4>
            <p class="badge bg-secondary">{{ user.role }}</p>
          </div>
          <div class="col-md-8">
            <ul class="list-group list-group-flush">
              <li class="list-group-item"><strong>Email:</strong> {{ user.email }}</li>
              <li class="list-group-item"><strong>Godina:</strong> {{ user.birth_year }}</li>
              <li class="list-group-item"><strong>Stanje:</strong> <span class="text-success fw-bold">{{ user.balance }} RSD</span></li>
            </ul>
            
            <hr>
            <h5>Ažuriraj Profil</h5>
            <form @submit.prevent="updateProfile" class="row g-3">
              <div class="col-md-6">
                <input v-model="editForm.email" placeholder="Email" class="form-control">
              </div>
              <div class="col-md-4">
                 <input v-model="editForm.birth_year" placeholder="Godina" type="number" class="form-control">
              </div>
              <div class="col-md-12">
                 <input v-model="editForm.profile_pic" placeholder="URL Slike profila" class="form-control">
              </div>
              <div class="col-12">
                <button type="submit" class="btn btn-warning btn-sm">Sačuvaj izmene</button>
              </div>
            </form>

            <div class="mt-4">
              <h5>Dodaj novac</h5>
              <form @submit.prevent="addMoney" class="d-flex gap-2">
                <input v-model="amount" type="number" class="form-control" placeholder="Iznos" required min="1">
                <button type="submit" class="btn btn-success">Uplati</button>
              </form>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">Istorija Kupovina</div>
      <div class="card-body">
        <table class="table table-striped" v-if="history.length > 0">
          <thead><tr><th>Datum</th><th>Proizvod</th><th>Količina</th><th>Ukupno</th></tr></thead>
          <tbody>
            <tr v-for="order in history" :key="order.id">
              <td>{{ new Date(order.date_purchased).toLocaleDateString() }}</td>
              <td>{{ order.product_name }}</td>
              <td>{{ order.quantity }}</td>
              <td>{{ order.total_price }} RSD</td>
            </tr>
          </tbody>
        </table>
        <p v-else>Nema prethodnih kupovina.</p>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() { return { user: null, amount: '', history: [], editForm: { email: '', birth_year: '', profile_pic: '' } }; },
  async mounted() { await this.fetchProfile(); await this.fetchHistory(); },
  methods: {
    async fetchProfile() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('/profile', { headers: { Authorization: `Bearer ${token}` } });
        this.user = res.data;
        this.editForm.email = this.user.email;
        this.editForm.birth_year = this.user.birth_year;
        this.editForm.profile_pic = this.user.profile_pic;
      } catch (e) { this.$router.push('/login'); }
    },
    async updateProfile() {
      try {
        const token = localStorage.getItem('token');
        await axios.put('/profile/update', this.editForm, { headers: { Authorization: `Bearer ${token}` } });
        alert("Profil ažuriran!");
        this.fetchProfile();
      } catch (e) { alert("Greška"); }
    },
    async fetchHistory() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('/history', { headers: { Authorization: `Bearer ${token}` } });
        this.history = res.data;
      } catch (e) {}
    },
    async addMoney() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/add-money', { amount: this.amount }, { headers: { Authorization: `Bearer ${token}` } });
        this.amount = '';
        this.fetchProfile();
      } catch (e) { alert("Greška"); }
    }
  }
};
</script>