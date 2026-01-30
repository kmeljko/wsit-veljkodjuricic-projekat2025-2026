<template>
  <div class="container mt-4">
    <h1>Admin Panel</h1>
    
    <div class="card mb-4">
      <div class="card-header bg-dark text-white">Dodaj novog Administratora</div>
      <div class="card-body">
        <form @submit.prevent="createAdmin" class="row g-3">
          <div class="col-md-4">
            <input v-model="newAdmin.username" placeholder="Username" class="form-control" required>
          </div>
          <div class="col-md-4">
            <input v-model="newAdmin.email" placeholder="Email" class="form-control" required>
          </div>
          <div class="col-md-4 d-flex gap-2">
            <input v-model="newAdmin.password" type="password" placeholder="Šifra" class="form-control" required>
            <button type="submit" class="btn btn-success">Dodaj</button>
          </div>
        </form>
      </div>
    </div>

    <h3>Svi Korisnici</h3>
    
    <div v-if="editingUser" class="card mb-3 border-warning">
      <div class="card-header bg-warning">Izmeni korisnika: {{ editingUser.username }}</div>
      <div class="card-body">
        <form @submit.prevent="updateUser" class="row g-2">
          <div class="col-md-5">
             <input v-model="editingUser.email" class="form-control" placeholder="Email">
          </div>
          <div class="col-md-4">
             <select v-model="editingUser.role" class="form-select">
                <option value="kupac">kupac</option>
                <option value="prodavac">prodavac</option>
                <option value="admin">admin</option>
             </select>
          </div>
          <div class="col-md-3">
             <button type="submit" class="btn btn-primary">Sačuvaj</button>
             <button @click="editingUser = null" type="button" class="btn btn-secondary">Otkaži</button>
          </div>
        </form>
      </div>
    </div>

    <table class="table table-bordered">
      <thead><tr><th>ID</th><th>Username</th><th>Email</th><th>Uloga</th><th>Akcija</th></tr></thead>
      <tbody>
        <tr v-for="user in users" :key="user.id">
          <td>{{ user.id }}</td>
          <td>{{ user.username }}</td>
          <td>{{ user.email }}</td>
          <td>
            <span :class="user.role === 'admin' ? 'badge bg-danger' : 'badge bg-secondary'">{{ user.role }}</span>
          </td>
          <td>
            <button @click="startEdit(user)" class="btn btn-warning btn-sm mx-1">Izmeni</button>
            <button v-if="user.role !== 'admin'" @click="deleteUser(user.id)" class="btn btn-danger btn-sm">Obriši</button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() { 
    return { 
      users: [],
      newAdmin: { username: '', email: '', password: '' },
      editingUser: null
    }; 
  },
  async mounted() {
    this.fetchUsers();
  },
  methods: {
    async fetchUsers() {
      try {
        const token = localStorage.getItem('token');
        const res = await axios.get('/admin/users', { headers: { Authorization: `Bearer ${token}` } });
        this.users = res.data;
      } catch (e) { this.$router.push('/'); }
    },
    async createAdmin() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/admin/create-admin', this.newAdmin, { headers: { Authorization: `Bearer ${token}` } });
        alert("Admin dodat!");
        this.newAdmin = { username: '', email: '', password: '' };
        this.fetchUsers();
      } catch (e) { alert(e.response?.data?.msg || "Greška"); }
    },
    async deleteUser(id) {
      if(!confirm("Sigurno?")) return;
      try {
        const token = localStorage.getItem('token');
        await axios.delete(`/admin/users/delete/${id}`, { headers: { Authorization: `Bearer ${token}` } });
        this.fetchUsers();
      } catch (e) { alert("Greška"); }
    },
    startEdit(user) {
        // Kopiramo objekat da ne menjamo direktno u tabeli pre save-a
        this.editingUser = { ...user };
    },
    async updateUser() {
        try {
            const token = localStorage.getItem('token');
            await axios.put(`/admin/users/update/${this.editingUser.id}`, 
                { email: this.editingUser.email, role: this.editingUser.role }, 
                { headers: { Authorization: `Bearer ${token}` } }
            );
            alert("Korisnik ažuriran!");
            this.editingUser = null;
            this.fetchUsers();
        } catch(e) { alert("Greška pri ažuriranju"); }
    }
  }
};
</script>