<template>
  <div class="container mt-5">
    <h2>Izmeni Proizvod</h2>
    <form @submit.prevent="updateProduct" v-if="form.name">
      <div class="mb-3">
        <label>Naziv</label>
        <input v-model="form.name" type="text" class="form-control" required>
      </div>
      <div class="row">
        <div class="col-md-6 mb-3">
          <label>Cena</label>
          <input v-model="form.price" type="number" class="form-control" required>
        </div>
        <div class="col-md-6 mb-3">
          <label>Količina</label>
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
      <button type="submit" class="btn btn-primary">Ažuriraj</button>
    </form>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  props: ['id'],
  data() { return { form: {} }; },
  async mounted() {
    const token = localStorage.getItem('token');
    const res = await axios.get(`/products/${this.id}`, { headers: { Authorization: `Bearer ${token}` } });
    this.form = res.data;
  },
  methods: {
    async updateProduct() {
      try {
        const token = localStorage.getItem('token');
        await axios.put(`/products/update/${this.id}`, this.form, { headers: { Authorization: `Bearer ${token}` } });
        this.$router.push('/');
      } catch (e) { alert("Greška"); }
    }
  }
};
</script>