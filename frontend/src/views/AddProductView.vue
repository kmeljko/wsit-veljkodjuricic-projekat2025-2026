<template>
  <div class="container mt-5">
    <h2>Dodaj Novi Proizvod</h2>
    <form @submit.prevent="addProduct">
      <div class="mb-3">
        <label>Naziv Proizvoda</label>
        <input v-model="form.name" type="text" class="form-control" required>
      </div>
      <div class="row">
        <div class="col-md-6 mb-3">
          <label>Cena (RSD)</label>
          <input v-model="form.price" type="number" class="form-control" required>
        </div>
        <div class="col-md-6 mb-3">
          <label>Količina na stanju</label>
          <input v-model="form.quantity" type="number" class="form-control" required>
        </div>
      </div>
      <div class="mb-3">
        <label>URL Slike</label>
        <input v-model="form.image_url" type="text" class="form-control">
      </div>
      <div class="mb-3">
        <label>Opis</label>
        <textarea v-model="form.description" class="form-control"></textarea>
      </div>
      <button type="submit" class="btn btn-success">Sačuvaj</button>
    </form>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  data() {
    return {
      form: { name: '', price: '', quantity: '', image_url: '', description: '' }
    };
  },
  methods: {
    async addProduct() {
      try {
        const token = localStorage.getItem('token');
        await axios.post('/products/add', this.form, {
          headers: { Authorization: `Bearer ${token}` }
        });
        this.$router.push('/');
      } catch (err) {
        alert("Greška");
      }
    }
  }
};
</script>